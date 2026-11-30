use std::{fs, path::PathBuf};

use serde::{Deserialize, Serialize};
use twintail_common::models::enums::Server;

/// A game account that was created by twintail and can be logged into again.
///
/// Since app version 7.1.1 the game only lets clients register a new account
/// after they solved an AWS WAF captcha, so keeping the account around means
/// the captcha only has to be solved once.
#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct Account {
    pub user_id: usize,
    pub credential: String,
}

/// Returns the directory where twintail stores its own files.
fn cache_dir() -> Option<PathBuf> {
    let base = std::env::var_os("APPDATA")
        .map(PathBuf::from)
        .or_else(|| std::env::var_os("XDG_CONFIG_HOME").map(PathBuf::from))
        .or_else(|| std::env::var_os("HOME").map(PathBuf::from))?;

    Some(base.join("twintail"))
}

/// Returns the path of the cached account for a server.
pub fn path(server: Server) -> Option<PathBuf> {
    let name = match server {
        Server::Japan => "japan",
        Server::Global => "global",
    };

    Some(cache_dir()?.join(format!("account-{name}.json")))
}

/// Loads the cached account for a server, if one exists.
pub fn load(server: Server) -> Option<Account> {
    let path = path(server)?;
    let contents = fs::read_to_string(path).ok()?;
    serde_json::from_str(&contents).ok()
}

/// Stores an account so that later runs can log in without a captcha.
///
/// Failing to write the cache is not fatal: the account is still usable for
/// the current run, the next run just has to register a new one.
pub fn save(server: Server, account: &Account) {
    let Some(path) = path(server) else {
        return;
    };

    if let Some(parent) = path.parent() {
        let _ = fs::create_dir_all(parent);
    }

    if let Ok(contents) = serde_json::to_string_pretty(account) {
        let _ = fs::write(path, contents);
    }
}

/// Removes the cached account for a server.
pub fn clear(server: Server) {
    if let Some(path) = path(server) {
        let _ = fs::remove_file(path);
    }
}
