use super::middleware::WasmProxyMiddleware;
use plist::Dictionary;
use plist_macro::plist_to_xml_string;
#[cfg(not(feature = "wasm"))]
use reqwest::Certificate;
use reqwest::{
    ClientBuilder,
    header::{HeaderMap, HeaderValue},
};
use reqwest_middleware::ClientBuilder as MwClientBuilder;
use rootcause::prelude::*;
use tracing::debug;
use tracing::warn;

#[cfg(not(feature = "wasm"))]
use crate::sideload::cert_identity::APPLE_ROOT;
use crate::{SideloadError, anisette::AnisetteClientInfo, util::plist::PlistDataExtract};

const URL_BAG: &str = "https://gsa.apple.com/grandslam/GsService2/lookup";

#[cfg(not(feature = "wasm"))]
fn init_retry_delay(retry: usize, headers: &HeaderMap) -> Option<u64> {
    let backoff = *[2, 4].get(retry)?;
    let Some(value) = headers.get(reqwest::header::RETRY_AFTER) else {
        return Some(backoff);
    };
    // Leave dates and long delays to a later manual attempt.
    let seconds = value.to_str().ok()?.trim().parse::<u64>().ok()?;
    (seconds <= 15).then_some(seconds.max(backoff))
}

pub struct GrandSlam {
    pub client: reqwest_middleware::ClientWithMiddleware,
    pub client_info: AnisetteClientInfo,
    url_bag: Dictionary,
}

impl GrandSlam {
    /// Create a new GrandSlam instance
    ///
    /// # Arguments
    /// - `client`: The reqwest client to use for requests
    pub async fn new(
        client_info: AnisetteClientInfo,
        debug: bool,
        proxy_url: Option<String>,
    ) -> Result<Self, Report> {
        let client =
            Self::build_reqwest_client(debug, proxy_url).context("Failed to build HTTP client")?;
        let base_headers = Self::base_headers(&client_info, false)?;
        let url_bag = Self::fetch_url_bag(&client, base_headers).await?;
        Ok(Self {
            client,
            client_info,
            url_bag,
        })
    }

    /// Fetch the URL bag from GrandSlam and cache it
    pub async fn fetch_url_bag(
        client: &reqwest_middleware::ClientWithMiddleware,
        base_headers: HeaderMap,
    ) -> Result<Dictionary, Report> {
        debug!("Fetching URL bag from GrandSlam");
        let resp = client
            .get(URL_BAG)
            .headers(base_headers)
            .send()
            .await
            .context("Failed to fetch URL Bag")?
            .text()
            .await
            .context("Failed to read URL Bag response text")?;

        let dict: Dictionary =
            plist::from_bytes(resp.as_bytes()).context("Failed to parse URL Bag plist")?;
        let urls = dict
            .get("urls")
            .and_then(|v| v.as_dictionary())
            .cloned()
            .ok_or_else(|| report!("URL Bag plist missing 'urls' dictionary"))?;

        Ok(urls)
    }

    pub fn get_url(&self, key: &str) -> Result<String, Report> {
        let url = self
            .url_bag
            .get_string(key)
            .context("Unable to find key in URL bag")?;
        Ok(url)
    }

    pub fn get(&self, url: &str) -> Result<reqwest_middleware::RequestBuilder, Report> {
        let builder = self
            .client
            .get(url)
            .headers(Self::base_headers(&self.client_info, false)?);

        Ok(builder)
    }

    pub fn get_sms(&self, url: &str) -> Result<reqwest_middleware::RequestBuilder, Report> {
        let builder = self
            .client
            .get(url)
            .headers(Self::base_headers(&self.client_info, true)?);

        Ok(builder)
    }

    pub fn put_sms(&self, url: &str) -> Result<reqwest_middleware::RequestBuilder, Report> {
        let builder = self
            .client
            .put(url)
            .headers(Self::base_headers(&self.client_info, true)?);

        Ok(builder)
    }

    pub fn post(&self, url: &str) -> Result<reqwest_middleware::RequestBuilder, Report> {
        let builder = self
            .client
            .post(url)
            .headers(Self::base_headers(&self.client_info, false)?);

        Ok(builder)
    }

    pub fn post_sms(&self, url: &str) -> Result<reqwest_middleware::RequestBuilder, Report> {
        let builder = self
            .client
            .post(url)
            .headers(Self::base_headers(&self.client_info, true)?);

        Ok(builder)
    }

    pub fn patch(&self, url: &str) -> Result<reqwest_middleware::RequestBuilder, Report> {
        let builder = self
            .client
            .patch(url)
            .headers(Self::base_headers(&self.client_info, false)?);

        Ok(builder)
    }

    pub async fn plist_request(
        &self,
        url: &str,
        body: &Dictionary,
        additional_headers: Option<HeaderMap>,
        retry_limit: Option<u32>,
    ) -> Result<Dictionary, Report> {
        #[cfg(not(feature = "wasm"))]
        let operation = body
            .get("Request")
            .and_then(plist::Value::as_dictionary)
            .and_then(|request| request.get("o"))
            .and_then(plist::Value::as_string);
        let mut headers = Self::base_headers(&self.client_info, false)?;
        if let Some(extra) = additional_headers {
            headers.extend(extra);
        }
        let xml = plist_to_xml_string(body);
        let mut retries_429 = retry_limit;
        #[cfg(not(feature = "wasm"))]
        let mut retries_503 = 0;
        let result = loop {
            let response = self
                .client
                .post(url)
                .headers(headers.clone())
                .body(xml.clone())
                .send()
                .await
                .context("Failed to send grandslam request")?;

            // Only the initial exchange is safe to retry on service unavailability.
            #[cfg(not(feature = "wasm"))]
            if operation == Some("init")
                && response.status() == reqwest::StatusCode::SERVICE_UNAVAILABLE
                && let Some(delay) = init_retry_delay(retries_503, response.headers())
            {
                drop(response);
                retries_503 += 1;
                warn!("GrandSlam init HTTP 503, retrying in {delay}s ({retries_503}/2)");
                tokio::time::sleep(std::time::Duration::from_secs(delay)).await;
                continue;
            }
            if let Some(retries) = &mut retries_429
                && response.status() == reqwest::StatusCode::TOO_MANY_REQUESTS
            {
                if *retries == 0 {
                    bail!("Received 429 Too Many Requests, no retries left");
                }
                warn!("Received 429 Too Many Requests, retrying request ({retries} retries left)");
                *retries -= 1;
                continue;
            }
            break response;
        };

        let resp = result
            .error_for_status()
            .context("Received error response from grandslam")?
            .text()
            .await
            .context("Failed to read grandslam response as text")?;

        // Server payloads can contain private account and provisioning data.
        let dict: Dictionary = plist::from_bytes(resp.as_bytes())
            .context("Failed to parse grandslam response plist")?;

        let response_plist = dict
            .get("Response")
            .and_then(|v| v.as_dictionary())
            .cloned()
            .ok_or_else(|| report!("grandslam response missing 'Response'"))?;

        Ok(response_plist)
    }

    fn base_headers(
        client_info: &AnisetteClientInfo,
        sms: bool,
    ) -> Result<reqwest::header::HeaderMap, Report> {
        let mut headers = reqwest::header::HeaderMap::new();
        if !sms {
            headers.insert("Content-Type", HeaderValue::from_static("text/x-xml-plist"));
            headers.insert("Accept", HeaderValue::from_static("text/x-xml-plist"));
        } else {
            headers.insert("Content-Type", HeaderValue::from_static("application/json"));
            headers.insert("Accept", HeaderValue::from_static("application/json"));
        }
        // GrandSlam can return 503 for the newer OS name supplied by some Anisette servers.
        let description = client_info.client_info.replacen("<macOS;", "<Mac OS X;", 1);
        headers.insert("X-Mme-Client-Info", HeaderValue::from_str(&description)?);
        headers.insert(
            "User-Agent",
            HeaderValue::from_str(&client_info.user_agent)?,
        );
        // Keep the common GrandSlam headers aligned with isideload 1.0.4.
        headers.insert(
            "X-Apple-Client-App-Name",
            HeaderValue::from_static("isideload"),
        );
        headers.insert(
            "X-Apple-I-Client-Bundle-Id",
            HeaderValue::from_static("me.nabdev.isideload"),
        );
        headers.insert(
            "X-Xcode-Version",
            HeaderValue::from_static("27.0 (27A5218g)"),
        );
        headers.insert(
            "X-Apple-App-Info",
            HeaderValue::from_static("com.apple.gs.xcode.auth"),
        );
        headers.insert("X-Apple-I-SRL-NO", HeaderValue::from_static("C02000010000"));
        headers.insert(
            reqwest::header::CONNECTION,
            HeaderValue::from_static("close"),
        );

        Ok(headers)
    }

    /// Build a reqwest client with the Apple root certificate
    ///
    /// # Arguments
    /// - `debug`: DANGER, If true, accept invalid certificates and enable verbose connection logging
    /// # Errors
    /// Returns an error if the reqwest client cannot be built
    pub fn build_reqwest_client(
        #[cfg(not(feature = "wasm"))] debug: bool,
        #[cfg(feature = "wasm")] _debug: bool,
        proxy_url: Option<String>,
    ) -> Result<reqwest_middleware::ClientWithMiddleware, Report> {
        #[cfg(not(feature = "wasm"))]
        let cert = Certificate::from_der(APPLE_ROOT)?;
        #[cfg(not(feature = "wasm"))]
        let client = ClientBuilder::new()
            .add_root_certificate(cert)
            .http1_title_case_headers()
            .danger_accept_invalid_certs(debug)
            .connection_verbose(debug)
            // .pool_max_idle_per_host(0)
            .build()?;
        #[cfg(feature = "wasm")]
        let client = ClientBuilder::new().build()?;

        let builder = MwClientBuilder::new(client);
        let builder = if let Some(proxy_url) = proxy_url {
            builder.with(WasmProxyMiddleware::new(proxy_url))
        } else {
            builder
        };
        Ok(builder.build())
    }
}

pub trait GrandSlamErrorChecker {
    fn check_grandslam_error(self) -> Result<Dictionary, Report<SideloadError>>;
}

impl GrandSlamErrorChecker for Dictionary {
    fn check_grandslam_error(self) -> Result<Self, Report<SideloadError>> {
        let result = match self.get("Status") {
            Some(plist::Value::Dictionary(d)) => d,
            _ => &self,
        };

        if result.get_signed_integer("ec").unwrap_or(0) != 0 {
            bail!(SideloadError::AuthWithMessage(
                result.get_signed_integer("ec").unwrap_or(-1),
                result.get_str("em").unwrap_or("Unknown error").to_string(),
            ))
        }

        Ok(self)
    }
}

#[cfg(test)]
mod application_identity_tests {
    use super::*;

    fn assert_upstream_identity(headers: &HeaderMap) {
        for (name, value) in [
            ("X-Apple-Client-App-Name", "isideload"),
            ("X-Apple-I-Client-Bundle-Id", "me.nabdev.isideload"),
            ("X-Apple-I-SRL-NO", "C02000010000"),
            ("X-Apple-App-Info", "com.apple.gs.xcode.auth"),
        ] {
            assert_eq!(headers.get_all(name).iter().count(), 1, "{name}");
            assert_eq!(headers[name], value);
        }
    }

    #[test]
    fn lookup_and_two_factor_share_the_upstream_headers() {
        let info = AnisetteClientInfo {
            client_info: "test-client".into(),
            user_agent: "test-agent".into(),
        };
        for sms in [false, true] {
            let headers = GrandSlam::base_headers(&info, sms).unwrap();
            assert_upstream_identity(&headers);
            let expected = if sms { "application/json" } else { "text/x-xml-plist" };
            assert_eq!(headers["Content-Type"], expected);
            assert_eq!(headers["Accept"], expected);
        }
    }

    #[test]
    fn grandslam_uses_compatible_os_name_without_changing_other_client_fields() {
        let compatible = "<Mac15,7> <Mac OS X;27.0;26A5378j> <test/macOS;1>";
        for (input, expected) in [
            ("<Mac15,7> <macOS;27.0;26A5378j> <test/macOS;1>", compatible),
            (compatible, compatible),
            ("custom-client", "custom-client"),
        ] {
            let info = AnisetteClientInfo {
                client_info: input.into(),
                user_agent: "custom-agent".into(),
            };
            let headers = GrandSlam::base_headers(&info, false).unwrap();
            assert_eq!(headers["X-Mme-Client-Info"], expected);
            assert_eq!(headers["User-Agent"], "custom-agent");
        }
    }

    #[cfg(not(feature = "wasm"))]
    #[test]
    fn init_retries_are_bounded_and_respect_retry_after() {
        let mut headers = HeaderMap::new();
        assert_eq!(init_retry_delay(0, &headers), Some(2));
        assert_eq!(init_retry_delay(1, &headers), Some(4));
        assert_eq!(init_retry_delay(2, &headers), None);
        for (value, delay) in [
            ("0", Some(2)),
            ("8", Some(8)),
            ("120", None),
            ("Fri, 01 Jan 2027 12:00:00 GMT", None),
        ] {
            headers.insert("Retry-After", HeaderValue::from_static(value));
            assert_eq!(init_retry_delay(0, &headers), delay);
        }
    }

    #[cfg(not(feature = "wasm"))]
    #[tokio::test]
    async fn login_reuses_resynced_data_and_stops_on_20970_at_either_step() {
        use crate::anisette::{
            AnisetteData, AnisetteDataGenerator, AnisetteDataResponse, AnisetteProvider,
        };
        use crate::auth::apple_account::{AppleAccount, LoginState};
        use reqwest_middleware::{Middleware, Next};
        use std::sync::{
            Arc,
            atomic::{AtomicUsize, Ordering},
        };
        use tokio::sync::RwLock;

        struct Provider;

        #[async_trait::async_trait]
        impl AnisetteProvider for Provider {
            async fn get_anisette_data(&self) -> Result<AnisetteDataResponse, Report> {
                Ok(AnisetteDataResponse::Data(AnisetteData::fixture("before")))
            }
            async fn resync(&self, sim: &str) -> Result<AnisetteDataResponse, Report> {
                assert_eq!(sim, "test-resync");
                Ok(AnisetteDataResponse::Data(AnisetteData::fixture("after")))
            }
            async fn get_client_info(&self) -> Result<AnisetteClientInfo, Report> {
                Ok(AnisetteClientInfo {
                    client_info: "<Test> <macOS;13.1;22C65>".into(),
                    user_agent: "test-agent".into(),
                })
            }
            async fn provision(&mut self, _: &Arc<GrandSlam>, _: bool) -> Result<(), Report> {
                panic!("unexpected provisioning")
            }
            fn reset_anisette_state(&self) -> Result<bool, Report> {
                panic!("unexpected reset")
            }
        }

        struct TestService {
            calls: Arc<AtomicUsize>,
            reject_init: bool,
        }

        #[async_trait::async_trait]
        impl Middleware for TestService {
            async fn handle(
                &self,
                req: reqwest::Request,
                _: &mut http::Extensions,
                _: Next<'_>,
            ) -> reqwest_middleware::Result<reqwest::Response> {
                let attempt = self.calls.fetch_add(1, Ordering::SeqCst);
                assert_upstream_identity(req.headers());
                assert_eq!(req.headers()["X-Mme-Client-Info"], "<Test> <Mac OS X;13.1;22C65>");
                assert_eq!(req.headers()["User-Agent"], "test-agent");
                let body: Dictionary =
                    plist::from_bytes(req.body().unwrap().as_bytes().unwrap()).unwrap();
                let request = body.get_dict("Request").unwrap();
                let operation = ["init", "init", "complete"][attempt];
                assert_eq!(request.get_str("o").unwrap(), operation);
                assert_eq!(request.get_str("u").unwrap(), "offline@example.invalid");
                let cpd = request.get_dict("cpd").unwrap();
                assert_eq!(cpd.get_str("capp").unwrap(), "Xcode");
                assert_eq!(cpd.get_str("X-Mme-Device-Id").unwrap(), "test-device");
                let marker = ["before", "after", "after"][attempt];
                assert_eq!(cpd.get_str("X-Apple-I-MD").unwrap(), marker);
                let response = if attempt == 0 {
                    plist_macro::plist!(dict { "Response": {
                        "Status": { "hsc": 434, "X-Apple-I-MD-DATA": "test-resync" }
                    } })
                } else if attempt == 1 && !self.reject_init {
                    // A synthetic challenge lets the real client construct its proof offline.
                    let salt = vec![1u8; 16];
                    let public = vec![2u8; 256];
                    plist_macro::plist!(dict { "Response": {
                        "s": salt, "B": public, "i": 1, "c": "test", "sp": "s2k"
                    } })
                } else {
                    plist_macro::plist!(dict { "Response": {
                        "Status": { "ec": -20970, "em": "test rejection" }
                    } })
                };
                Ok(http::Response::new(plist_to_xml_string(&response)).into())
            }
        }

        #[allow(deprecated)]
        let _ = rustls::crypto::ring::default_provider().install_default();
        for (reject_init, stage, expected_calls) in [(true, "initial", 2), (false, "proof", 3)] {
            let calls = Arc::new(AtomicUsize::new(0));
            let gs = GrandSlam {
                client: MwClientBuilder::new(reqwest::Client::new())
                    .with(TestService { calls: calls.clone(), reject_init })
                    .build(),
                client_info: Provider.get_client_info().await.unwrap(),
                url_bag: plist_macro::plist!(dict { "gsService": "https://example.invalid" }),
            };
            let mut account = AppleAccount {
                email: "offline@example.invalid".into(),
                spd: None,
                anisette_generator: AnisetteDataGenerator::new(Arc::new(RwLock::new(Provider))),
                grandslam_client: Arc::new(gs),
                trusted_phone_numbers: None,
                login_state: LoginState::NeedsLogin,
                debug: false,
                last_error: None,
                err_429_retries: Some(10),
            };
            let result = account
                .login("offline", |_| async { panic!("unexpected 2FA") })
                .await;
            let error = result.unwrap_err().to_string();
            assert!(error.contains(&format!("GrandSlam error during {stage} login request")));
            assert!(error.contains("Auth error -20970"));
            assert_eq!(calls.load(Ordering::SeqCst), expected_calls);
        }
    }

    #[cfg(not(feature = "wasm"))]
    #[tokio::test]
    async fn only_init_recovers_from_http_503() {
        use reqwest_middleware::{Middleware, Next};
        use std::sync::{
            Arc,
            atomic::{AtomicUsize, Ordering},
        };

        struct TestService {
            calls: Arc<AtomicUsize>,
            failures: usize,
        }

        #[async_trait::async_trait]
        impl Middleware for TestService {
            async fn handle(
                &self,
                req: reqwest::Request,
                _extensions: &mut http::Extensions,
                _next: Next<'_>,
            ) -> reqwest_middleware::Result<reqwest::Response> {
                assert_upstream_identity(req.headers());
                assert_eq!(req.headers()["Connection"], "close");
                let unavailable = self.calls.fetch_add(1, Ordering::SeqCst) < self.failures;
                let response = http::Response::builder()
                    .status(if unavailable { 503 } else { 200 })
                    .body("<plist><dict><key>Response</key><dict/></dict></plist>")
                    .unwrap();
                Ok(response.into())
            }
        }

        #[allow(deprecated)]
        let _ = rustls::crypto::ring::default_provider().install_default();
        let client = reqwest::Client::new();
        for (operation, failures, attempts, success) in [
            ("init", 1, 2, true),
            ("init", 3, 3, false),
            ("complete", 1, 1, false),
            ("apptokens", 1, 1, false),
            ("", 1, 1, false),
        ] {
            let calls = Arc::new(AtomicUsize::new(0));
            let gs = GrandSlam {
                client: MwClientBuilder::new(client.clone())
                    .with(TestService { calls: calls.clone(), failures })
                    .build(),
                client_info: AnisetteClientInfo {
                    client_info: "test-client".into(),
                    user_agent: "test-agent".into(),
                },
                url_bag: Dictionary::new(),
            };
            let body = plist_macro::plist!(dict { "Request": { "o": operation } });
            let result = gs
                .plist_request("https://example.invalid", &body, None, Some(10))
                .await;
            assert_eq!(calls.load(Ordering::SeqCst), attempts);
            assert_eq!(result.is_ok(), success, "{operation}: {result:?}");
            if let Err(error) = result {
                assert!(error.to_string().contains("HTTP status server error (503"));
            }
        }
    }
}
