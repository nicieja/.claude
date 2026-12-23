# Ruby idioms

Read this before you write or review Ruby, and read [rails-guide.md](rails-guide.md) too when the code is part of a Rails app. Each rule gives the idiom to use and the mistake it replaces.

**The app comes first.** Its own skills, docs, linter, and existing patterns win, and this file decides only what they leave open.

**Check the Ruby version** in `.ruby-version` or `Gemfile.lock`. A one-line pattern with `=>` needs Ruby 3.1, `Data.define` needs 3.2, and the block parameter `it` needs 3.4.

## Errors

A bug raises, and the exception says what went wrong. Don't turn a failure into a default value, a `nil`, or a log line.

- Raise with the failing value and what the code expected, such as `raise ArgumentError, "Expected a positive amount, got #{amount.inspect}"`. A message without the value sends the reader to a debugger.
- Rescue `StandardError` or something narrower, never `Exception`, which also catches signals and `NoMemoryError`.
- Rescue only where you can do something the caller needs, such as wrap an error from a library at the boundary in the app's own error. Re-raise with a bare `raise` when you only add context.
- When code raises its own errors, give them one base class per area, defined with `Class.new`, such as `Error = Class.new(StandardError)` and `CardDeclined = Class.new(Error)` inside `Billing`. A caller then rescues at the level it needs.
- Use an exception for a failure that's a bug or that the caller can't plan for. Use a return value for an outcome the domain expects, such as a card that is declined, and give the outcome a name, such as a state on the model or a `Data` value. Don't build a generic result object that every call has to unwrap.
- Don't add a retry, a timeout, or a fallback that nobody asked for. Whether a failure retries, degrades, or alerts is a person's call.

## Values that must be there

- Read a required key with `fetch`, such as `config.fetch(:api_key)` or `ENV.fetch("API_URL")`. A missing key raises `KeyError` at the line that needed it, where `[]` returns `nil` and fails three calls later.
- Give `fetch` a default only when the domain has a default, such as `options.fetch(:page, 1)`.
- Don't chain `&.` to step over a `nil` that shouldn't be there. Use `&.` only when `nil` is a legitimate value at that point, such as an optional association.
- Write a guard clause at the top of a method for a case the method legitimately skips, and keep the main path unindented.

## Data from outside

Data that comes from outside the process, such as a parsed JSON body, an HTTP response, or a file, is checked once, where it enters, and trusted after.

- Destructure it with a pattern, which checks its keys and types and binds the names in one step. `payload => { outcome: String => outcome }` raises `NoMatchingPatternError` when a key is missing or has the wrong type. Its keys are symbols, so read JSON with `JSON.parse(body, symbolize_names: true)`. A plain `JSON.parse` returns string keys, and the pattern then raises on every payload.
- Use `case`/`in` when the payload comes in a few legitimate formats, with one branch for each format. Leave out the `else` when no other format is legitimate. A payload in any other format then raises `NoMatchingPatternError`.
- Turn the checked payload into a value object at the boundary, and pass the value object inward, not the hash.

## Value objects

- Use `Data.define` for a small immutable value, such as `Money = Data.define(:cents, :currency)`. It gives equality, keyword construction, `with` for a changed copy, and pattern matching.
- Return a value object from a method instead of a hash or an array with positions that the caller has to remember.
- Don't reach for `Struct` or `OpenStruct`. `Struct` is mutable, and `OpenStruct` hides typos.

## Methods and objects

- Make few methods public. A method that only the class calls goes under `private`, and so does an `attr_reader` that only the class reads.
- Name a method after what it achieves, not how, such as `overdue?` over `check_due_date`. A method that ends in `?` returns a boolean. A method that ends in `!` raises on failure or changes its receiver, and has a safe twin without the `!`.
- Pass more than two arguments, or any boolean, as keyword arguments.
- Give a dependency as a keyword argument with a default when a test needs to swap it, such as `def initialize(clock: Time)`. Don't hold it in a class-level global that tests assign.
- Ask an object to do something, and don't pull its data out to decide for it. A chain such as `order.customer.address.country` makes the caller depend on three classes. Give `Order` a method that returns the country instead.
- Write an endless method, such as `def total = items.sum(&:price)`, only for one short expression.
- Use the numbered parameter `it` only in a one-line block, such as `prices.map { it * 2 }`. Give the parameter a name in a longer block.

## Collections

- `filter_map` selects and maps in one pass, and `sum`, `tally`, `group_by`, `partition`, `each_slice`, `zip`, `to_h { }`, and `min_by` replace the loops that build them by hand. In Rails, `index_by` and `pluck` do too.
- Build a hash or array with `each_with_object` or `to_h` with a block, not `inject` with a mutable accumulator.
- Build a long string with `<<` on `+""`, or with `join`, not `+=` in a loop.
- Don't change a string literal in place. Write `+"text"` or `String.new` when you need a mutable string.

## Memoization

- `@total ||= compute_total` recomputes each time when the value is `nil` or `false`. When the value can be either, check `defined?(@total)` first:

```ruby
def discount
  return @discount if defined?(@discount)

  @discount = find_discount
end
```

- Memoize only a value that can't change for the object's life. Don't memoize in a class-level variable, because it stays set across requests.

## The order in a class

A reader goes down a class one level of detail at a time. Lay each class out in this order:

1. `include`, `extend`, and `prepend`
2. Constants
3. Class macros, such as `belongs_to`, `validates`, `scope`, and `attr_reader`
4. Class methods
5. `initialize`
6. Public methods, the entry points first
7. `private` methods

Within the public methods and within the private ones, keep the methods of one level of detail together, then the helpers that they call, then the helpers of those. Don't put each helper right under its one caller, because that scatters the steps of the top method across the file:

```ruby
def settle
  charge
  notify
end

private

def charge = gateway.charge(card, amount)
def notify = receipt_mailer.deliver(self)

def gateway = Gateway.new(region:)
def receipt_mailer = ReceiptMailer.with(locale:)
```

## Size

When a cop refuses a class for its length or a method for its number of parameters, split it along the concepts or steps that it hides. Don't raise the limit or disable the cop for one case.

A method does one thing at one level of detail, and a step with a name in the domain gets its own method, as in `settle` above. Lay a call out over as many lines as it reads best in. Don't squeeze arguments onto one line, or tack a condition onto a long line, to make a method look short.
