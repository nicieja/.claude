# Notifications

Read this before you add an in-app notification, or an email that bundles several of them.

## A notification is a record

A notification is a row for one user about one thing that happened. The client reads the list through the API, and email is a second way to deliver the same rows.

```ruby
class Notification < ApplicationRecord
  belongs_to :user
  belongs_to :source, polymorphic: true

  scope :unread, -> { where(read_at: nil) }
  scope :recent, -> { order(created_at: :desc) }

  def read!
    update!(read_at: Time.current)
  end

  def read?
    read_at.present?
  end
end
```

- Store `read_at`, not a `read` boolean. The timestamp answers whether and when, and "mark as unread" sets it back to `nil`.
- Point `source` at the record the notification is about, such as a comment or an order. When the app needs `source.comment?` style checks across many source types, read about delegated types in [rails-database.md](rails-database.md).
- Index `[user_id, read_at]` and `[user_id, created_at]`, since every query filters by user.
- Mark many as read with one query, as in `Current.user.notifications.unread.update_all(read_at: Time.current)`.

## Create notifications in the domain method

The method that does the domain action decides who to notify and creates the rows in its transaction.

```ruby
class Comment < ApplicationRecord
  def self.post!(card:, author:, body:)
    transaction do
      comment = card.comments.create!(author: author, body: body)
      card.watchers.excluding(author).each do |watcher|
        watcher.notifications.create!(source: comment)
      end
      comment
    end
  end
end
```

- Leave out an `after_create` on the source that creates notifications. The reader of `Comment.post!` then sees every row the action writes.
- Use `insert_all` when one action notifies many users and the rows don't need callbacks or validations.
- Notify from a job when the recipient list is large. Pass the source record to the job, and read [rails-jobs.md](rails-jobs.md) for enqueueing after the commit.

## Endpoints

Model reading as a resource, like every other action.

```ruby
resources :notifications, only: :index do
  scope module: :notifications do
    resource :reading, only: %i[create destroy]
  end
end

namespace :notifications do
  resource :bulk_reading, only: :create
end
```

- `POST /notifications/:id/reading` marks one as read, and `DELETE` marks it unread.
- `POST /notifications/bulk_reading` marks all of the user's notifications as read.
- The index returns `Current.user.notifications.recent` with a cursor, as [rails-filtering.md](rails-filtering.md) shows, and `stale?` around the JSON, so a client that polls gets a 304 until something changes.

## User settings

Put notification preferences on a settings model that belongs to the user, not as more columns on `users`.

```ruby
class User::Settings < ApplicationRecord
  belongs_to :user

  enum :email_frequency, { never: "never", hourly: "hourly", daily: "daily" }, prefix: :email, validate: true

  def bundle_period
    { "hourly" => 1.hour, "daily" => 1.day }.fetch(email_frequency)
  end
end
```

`bundle_period` calls `fetch`, so a caller that asks for the period of `never` gets a `KeyError` instead of a made-up default.

## Bundling email

When notifications arrive faster than a user wants email, send one email per time window that lists every unread notification in it.

```ruby
class Notification::Bundle < ApplicationRecord
  belongs_to :user
  enum :status, { pending: "pending", delivered: "delivered" }, validate: true

  scope :due, -> { pending.where(ends_at: ..Time.current) }

  def notifications
    user.notifications.unread.where(created_at: starts_at...ends_at)
  end

  def deliver
    with_lock do
      return if delivered?
      NotificationMailer.with(user: user, notifications: notifications.to_a).digest.deliver_now
      delivered!
    end
  end
end
```

- Find the notifications by time window, with no foreign key from a notification to its bundle.
- Back "one pending bundle per user" with a partial unique index on `user_id` where `status = 'pending'`.
- `deliver` checks `delivered?` under a lock, so a job that runs twice sends one email.
- Delivering due bundles needs a recurring job. When the app has no scheduler yet, read [rails-jobs.md](rails-jobs.md) and ask the person before you add one.

## Unsubscribe

An unsubscribe link works without a bearer token. Its controller skips authentication and finds the user by a signed token.

```ruby
class UnsubscribesController < ApplicationController
  skip_before_action :authenticate

  def create
    user = User.find_by_token_for!(:unsubscribe, params.expect(:token))
    user.settings.email_never!
    head :no_content
  end
end
```

`find_by_token_for!` raises `ActiveSupport::MessageVerifier::InvalidSignature` for a bad or expired token. Rails answers that with a 500 unless the person decides on another status. Read [rails-email.md](rails-email.md) for the token and the `List-Unsubscribe` headers.

## Testing notifications

- Test the domain method: who gets a row and who doesn't, the author included.
- Test bundling with `travel_to` on both sides of a window's end.
- Test `deliver` twice and assert one email, with `assert_emails 1`.
