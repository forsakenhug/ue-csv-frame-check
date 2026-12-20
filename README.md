# UE CSV Frame Check

Gate frame-time summaries on the number of frame rows actually captured. A plain Unreal CSV Profiler export can have a header, one row per frame, a repeated header and a metadata trailer. Counting lines can count the trailer as frames; computing a median alone does not reveal a short capture.

```sh
python ue_csv_frame_check.py capture.csv --min-frames 600
```

- **0**: at least the requested number of frame rows.
- **1**: capture parsed, but has fewer frame rows than requested.
- **2**: invalid arguments, unreadable file, or unsupported/malformed capture.

The check understands an `EVENTS` header, CSV-quoted events, the optional repeated header and bracketed metadata. It checks that newly added stat columns are represented in the final header and rejects rows narrower than the current width. This is for plain, UTF-8 Unreal profiler CSVs. It does not validate individual timings, recover missing frames, inspect frame IDs, or prove the Unreal process was kept alive long enough. Run it after the producer closes the file and before computing medians.

No dependencies. Run the synthetic fixtures with `python -m unittest -v`. Format reference: [Epic's CSV Profiler guide](https://dev.epicgames.com/documentation/unreal-engine/csv-profiler?application_version=4.27).
