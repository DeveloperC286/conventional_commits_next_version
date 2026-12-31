use std::sync::OnceLock;

use anyhow::{Context, Result};
use log::{debug, trace};
use regex::Regex;

// Expand the shared scope pattern to a string literal for concat!().
macro_rules! optional_scope {
    () => {
        r"(\(([[:alnum:][:space:]_-])*\))?"
    };
}

const MAJOR_TITLE_PATTERN: &str = concat!(
    r"(?i)^([[:space:]])*(([[:alnum:]])+)(!",
    optional_scope!(),
    "|",
    optional_scope!(),
    "!):"
);
const MAJOR_FOOTER_PATTERN: &str = r"\nBREAKING([ -])CHANGE:";
const MINOR_PATTERN: &str = concat!(r"(?i)^([[:space:]])*feat", optional_scope!(), ":");
const PATCH_PATTERN: &str = concat!(r"(?i)^([[:space:]])*fix", optional_scope!(), ":");

pub(super) struct Commit {
    message: String,
}

impl Commit {
    pub(super) fn from_commit_message<T: Into<String>>(message: T) -> Commit {
        Commit {
            message: message.into(),
        }
    }

    pub(super) fn from_git(commit: &git2::Commit) -> Result<Commit> {
        let message = commit
            .message()
            .with_context(|| {
                format!(
                    "Can not read the commit message for the commit with the hash '{}'.",
                    commit.id()
                )
            })?
            .to_string();

        trace!(
            "Found the commit message {message:?} for the commit with the hash '{}'.",
            commit.id()
        );

        Ok(Commit { message })
    }

    pub(super) fn is_major_increment(&self) -> bool {
        self.is_major_title_increment() || self.is_major_footer_increment()
    }

    fn is_major_title_increment(&self) -> bool {
        static REGEX: OnceLock<Regex> = OnceLock::new();
        let regex = REGEX.get_or_init(|| Regex::new(MAJOR_TITLE_PATTERN).unwrap());

        match regex.is_match(&self.message) {
            true => {
                debug!(
                    "{:?} matches a major title Semantic Versioning increment commit message.",
                    self.message
                );
                true
            }
            false => false,
        }
    }

    fn is_major_footer_increment(&self) -> bool {
        static REGEX: OnceLock<Regex> = OnceLock::new();
        let regex = REGEX.get_or_init(|| Regex::new(MAJOR_FOOTER_PATTERN).unwrap());

        match regex.is_match(&self.message) {
            true => {
                debug!(
                    "{:?} matches a major footer Semantic Versioning increment commit message.",
                    self.message
                );
                true
            }
            false => false,
        }
    }

    pub(super) fn is_minor_increment(&self) -> bool {
        static REGEX: OnceLock<Regex> = OnceLock::new();
        let regex = REGEX.get_or_init(|| Regex::new(MINOR_PATTERN).unwrap());

        match regex.is_match(&self.message) {
            true => {
                debug!(
                    "{:?} matches a minor Semantic Versioning increment commit message.",
                    self.message
                );
                true
            }
            false => false,
        }
    }

    pub(super) fn is_patch_increment(&self) -> bool {
        static REGEX: OnceLock<Regex> = OnceLock::new();
        let regex = REGEX.get_or_init(|| Regex::new(PATCH_PATTERN).unwrap());

        match regex.is_match(&self.message) {
            true => {
                debug!(
                    "{:?} matches a patch Semantic Versioning increment commit message.",
                    self.message
                );
                true
            }
            false => false,
        }
    }
}

#[cfg(test)]
mod tests;
