# Upgrade guide

The reference `/code-upgrade-stack` loads every run. What changed between two versions comes from `fetch-notes.py`. This file has what the release notes don't say, such as how to rule on a default and what goes wrong.

## Where versions are pinned

Search from the repo's root, because a pin can be outside the app's directory:

```sh
git ls-files | grep -E '(^|/)(\.ruby-version|\.tool-versions|\.?mise[^/]*|Gemfile|render\.yaml|app\.json|\.rubocop\.yml|[^/]*Dockerfile[^/]*)$|^\.github/workflows/'
git grep -nIiE 'ruby[^0-9]{0,20}[0-9]+\.[0-9]+|load_defaults' -- ':(exclude)*CHANGELOG*' ':(exclude)*Gemfile.lock'
git grep -nE "^    rails \(|^ *gem [\"']rails[\"']" -- '*Gemfile' '*Gemfile.lock'
git grep -nEA1 'RUBY VERSION|BUNDLED WITH' -- '*Gemfile.lock'
```

Open each file that the first command lists. The second one misses a bare number, as in `.ruby-version`, and a version on the line after its name, as in `render.yaml` or a CI matrix. The other places to check:

- `config.load_defaults`, and `config/initializers/new_framework_defaults_*.rb`
- `BUNDLED WITH` in `Gemfile.lock`, because a new Ruby comes with a new Bundler
- a README, an `AGENTS.md`, or a `CLAUDE.md` that states the version

In a repo with several apps, record the pins of each one, and upgrade only the app you were asked about.

## Searches that the notes don't suggest

Run these in the app's directory:

```sh
# A setting the app already overrides hides the new default
git grep -nE 'config\.[a-z0-9_.]+ *=' -- config
# Code that branches on a version
git grep -nE 'Rails\.version|RUBY_VERSION|Gem::Version'
# Patches of framework methods that may have changed
git grep -nE 'class_eval|prepend|alias_method' -- lib config/initializers
# Raw queries see a change in the database adapter first
git grep -nE 'select_value|select_all|exec_query|execute\('
# Tokens and cookies from before the deploy have to stay readable
git grep -nE 'MessageVerifier|MessageEncryptor|signed_id|generates_token_for'
# A new digest or key setting makes these columns unreadable, and lookups by them find nothing
git grep -nE '^ *encrypts '
# The old and the new version read the same cache during a deploy
git grep -nE 'Marshal|Rails\.cache'
# Constants to look up in the new version's source. Loading every file misses one in the
# `included do` of a concern that nothing uses
git grep -nE '(Active|Action)[A-Z][a-z]+::[A-Z][A-Za-z:]+' -- app lib config
# The gems that limit the Rails version, each with its limit
awk '/^    [^ ]/ {gem=$1" "$2} /^      (rails|railties|active|action)[a-z_]* \(.*(<|~>)/ {print gem ": " $0}' Gemfile.lock
```

For Ruby, search for a `require` of each library that `fetch-notes.py` prints. Loading every file misses one inside a method.

## Act or Ask

Rule on what a client or a user of this app could notice, not on how safe the change looks. A default that nothing in the app reaches is an Act, with the search or the recording that shows it.

- **Ask**: a client can see that a response changed, down to a header or the text of its JSON. An input that worked, or gave `nil`, now raises. A token, a cookie, or a cached value from before the deploy stops working. Or a server that still runs the old version can't read a job, a cookie, or a cached value from the new one, which also breaks a rollback.
- **Act**: only speed, logs, instrumentation, or the format of generated files changes. A default that raises in development and tests alone is an Act too.
- **Skip**: the app doesn't load the framework. `config/application.rb` shows which railties it requires.

An API whose only client is in the same repo still gets an Ask. The user may answer it in a minute, but it's a change they didn't ask for.

## An app without tests

Compare its replies before and after the upgrade. Record the old version twice first. When those recordings differ, the comparison doesn't show anything yet.

- Record in production mode, because development adds its own headers and comments.
- Cover the `GET` routes, and the main flows with their forms, such as sign-up, sign-in, and sign-out. Add a request for JSON, and one with a bad parameter.
- Send `X-Forwarded-Proto: https` with every request, because with `config.force_ssl` every plain request gets the same redirect.
- Save the status, the headers, and the body. Replace values that change on each request, such as cookies, tokens, and request IDs.
- List each route that already fails or only redirects, because it can't show a change.

## Traps

- **mise can install more than you need.** Without a tool's name, `mise install` and `mise exec` install every missing tool in the user's config. Run `mise install ruby@<version>`, and call the new Ruby by its path.
- **A native gem that crashes on `require`** was built for the old Ruby. Run `bundle pristine <gem>`.
- **The upgrade guide can describe a change that was undone.** Rails 8.1.0 sorted the columns in `db/schema.rb`, a later 8.1 release put the old order back, and the guide still has the change. Search `changelog.md` for `Revert`.
- **A gem that accepts the new version can still fail on it,** because most gems leave out an upper limit. net-imap 0.5.9 accepts every Ruby since 3.1, and it crashes on load in 4.0. phlex-rails 2.3.1 works in development on Rails 8.1, and stops production from booting.
- **`bundle update rails` without `--conservative`** moves gems that the upgrade doesn't need.
- **The tests pass and production fails to boot,** because tests load files one by one.
- **A default set in an initializer can come too late,** because the framework may have read it already. Put each old value in `config/application.rb`.
- **The notes don't have every old value.** `Regexp.timeout` (Rails 8.0) and `config.log_file_size` (7.1) were `nil`.
