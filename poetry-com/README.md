# poetry-com

A TokenRoll request and starter consumer.

## Run

```bash
tokenroll poetry-com/request.roller poetry-com/source.roller
```

## Customize

- Edit `request.roller` to change the URL or request name.
- Copy `source.roller` to create additional consumers of the same request.
- Add `section`, `start_after`, and `stop_before` to a consumer's `[source]` table to extract a section of the fetched page.
