# Background jobs

Read this before you add a job or change how a job retries.

## The queue backend

Check what `config/` sets as `config.active_job.queue_adapter`. When nothing sets it, Rails runs jobs with the `:async` adapter, a thread pool inside the web process. A job waits in memory, and a restart or a deploy drops every job that hasn't run. Tests use the test adapter, which holds jobs until a test runs them.

Picking a durable backend, such as a database-backed queue or one on Redis, is the person's call. Ask before you add one. Until then, don't write code that depends on a backend's own features, such as a recurring schedule.

## A job calls one model method

The job is a thin wrapper around a model method, and a model test calls that method directly.

```ruby
class Order::ReceiptJob < ApplicationJob
  def perform(order, user:)
    order.send_receipt(to: user)
  end
end

class Order < ApplicationRecord
  def send_receipt_later(to:)
    Order::ReceiptJob.perform_later(self, user: to)
  end

  def send_receipt(to:)
    OrderMailer.with(order: self, user: to).receipt.deliver_now
  end
end
```

- Name the pair `do_thing` and `do_thing_later`. The plain name sends the receipt, and the `_later` name enqueues the job that calls it.
- Put the job under the model's namespace, as in `Order::ReceiptJob`.
- Pass records as arguments. Active Job sends a record as its GlobalID and loads it again when the job runs. The job then reads the row as it is at that moment.
- Pass the user as an argument. `Current` resets after each request, and a job runs with `Current.user` set to `nil`.

## Enqueue after the commit

`enqueue_after_transaction_commit` is `false` by default from Rails 8.0 on. In 7.2 the queue adapter decides, and older versions don't have the setting. A job enqueued inside a transaction can run before the transaction commits, and then it loads a row that isn't there yet or reads the old values.

```ruby
def ship!
  transaction do
    update!(status: :shipped)
    shipments.create!(address: shipping_address)
  end
  send_receipt_later(to: user)
end
```

Enqueue after the `transaction` block, as above. To make every job wait for the commit, set `self.enqueue_after_transaction_commit = true` in `ApplicationJob` (`:always` in Rails 7.2), and tell the person, since it changes when each job enqueues.

Enqueue many jobs with one call to `ActiveJob.perform_all_later(jobs)`, which sends them to the backend together.

## A job can run twice

A backend may run a job again, after a crash or a retry. Write the model method so a second run reaches the same end state as the first.

- Check the state the method sets before you act, as in `return if receipt_sent_at?`, and set it in the same transaction as the work.
- Back a "create once" rule with a unique index. A second run then fails on the constraint and doesn't write a duplicate row.
- Lock the row with `with_lock` when two runs could read the same state at once.
- Send an external request with an idempotency key, such as the record's ID, when the service accepts one.

A job that walks many rows and can stop halfway includes `ActiveJob::Continuable`, which saves a cursor after each step and resumes from it on the next run.

```ruby
class Board::ReindexJob < ApplicationJob
  include ActiveJob::Continuable

  def perform(board)
    step :reindex do |step|
      board.cards.find_each(start: step.cursor) do |card|
        card.reindex
        step.advance! from: card.id
      end
    end
  end
end
```

## Retries are the person's call

Whether a failure retries, degrades, alerts, or drops is the person's decision. Don't add `retry_on` or `discard_on` on your own, and don't uncomment the examples in `ApplicationJob`. Ask, with the error class and what each choice would do.

The mechanism, once the person has decided:

```ruby
class Order::ReceiptJob < ApplicationJob
  retry_on Net::OpenTimeout, wait: :polynomially_longer, attempts: 5
  discard_on ActiveJob::DeserializationError
end
```

- `retry_on` runs the job again after the wait, and raises the error once the attempts run out. The error tracker then records the failure.
- `discard_on` drops the job without an error. Use it only where the person said a dropped job is fine, such as a record deleted before its job ran.
- An error with no `retry_on` fails the job, and the backend's own failure handling applies.
- Don't `rescue` inside `perform` to keep a job from failing. A failed job is how the person finds out.

## Testing jobs

Test the model method directly, and test the enqueue in the test of the method that enqueues.

```ruby
test "shipping enqueues the receipt" do
  assert_enqueued_with(job: Order::ReceiptJob, args: [orders(:paid), { user: users(:ada) }]) do
    orders(:paid).ship!
  end
end

test "shipping sends the receipt" do
  perform_enqueued_jobs { orders(:paid).ship! }

  assert_emails 1
end
```

Run a job twice in a test when its idempotence matters, and assert the end state is the same.
