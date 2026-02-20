# sparse

> **s**dk-api + **parse**

Turn MSDN's Windows SDK API into a `.json` file **(and do so fast!)**

## Example (`CreateFileW`)

The generated JSON for `CreateFileW` looks like this:
<details>

```json
{
  "CreateFileW": {
    "header": "fileapi.h",
    "lib": "Kernel32.lib",
    "dll": "Kernel32.dll",
    "min_client_version": "Windows XP [desktop apps only]",
    "min_server_version": "Windows Server 2003 [desktop apps only]",
    "metadata": {
      "UID": "NF:fileapi.CreateFileW",
      "title": "CreateFileW function (fileapi.h)",
      "api_type": [
        "DllExport"
      ],
      "api_location": [
        "api-ms-win-core-file-l1-2-5.dll",
        "api-ms-win-core-file-l1-2-4.dll",
        "api-ms-win-core-file-l1-2-3.dll",
        "Kernel32.dll",
        "API-MS-Win-Core-File-l1-1-0.dll",
        "KernelBase.dll",
        "API-MS-Win-Core-File-l1-2-0.dll",
        "API-MS-Win-Core-File-l1-2-1.dll",
        "API-MS-Win-Core-File-l1-2-2.dll",
        "API-MS-Win-DownLevel-Kernel32-l1-1-0.dll",
        "MinKernelBase.dll"
      ],
      "api_name": [
        "CreateFile",
        "CreateFileA",
        "CreateFileW"
      ]
    },
    "params": {
      "lpFileName": {
        "directions": [
          "in"
        ],
        "values": {}
      },
      "dwDesiredAccess": {
        "directions": [
          "in"
        ],
        "values": {}
      },
      "dwShareMode": {
        "directions": [
          "in"
        ],
        "values": {
          "FILE_SHARE_DELETE": 4,
          "FILE_SHARE_READ": 1,
          "FILE_SHARE_WRITE": 2
        }
      },
      "lpSecurityAttributes": {
        "directions": [
          "in",
          "optional"
        ],
        "values": {}
      },
      "dwCreationDisposition": {
        "directions": [
          "in"
        ],
        "values": {
          "CREATE_ALWAYS": 2,
          "CREATE_NEW": 1,
          "OPEN_ALWAYS": 4,
          "OPEN_EXISTING": 3,
          "TRUNCATE_EXISTING": 5
        }
      },
      "dwFlagsAndAttributes": {
        "directions": [
          "in"
        ],
        "values": {
          "FILE_ATTRIBUTE_ARCHIVE": 32,
          "FILE_ATTRIBUTE_ENCRYPTED": 16384,
          "FILE_ATTRIBUTE_HIDDEN": 2,
          "FILE_ATTRIBUTE_NORMAL": 128,
          "FILE_ATTRIBUTE_OFFLINE": 4096,
          "FILE_ATTRIBUTE_READONLY": 1,
          "FILE_ATTRIBUTE_SYSTEM": 4,
          "FILE_ATTRIBUTE_TEMPORARY": 256,
          "FILE_FLAG_BACKUP_SEMANTICS": 33554432,
          "FILE_FLAG_DELETE_ON_CLOSE": 67108864,
          "FILE_FLAG_NO_BUFFERING": 536870912,



          "FILE_FLAG_POSIX_SEMANTICS": 16777216,
          "FILE_FLAG_RANDOM_ACCESS": 268435456,
          "FILE_FLAG_SESSION_AWARE": 8388608,
          "FILE_FLAG_SEQUENTIAL_SCAN": 134217728,
          "FILE_FLAG_WRITE_THROUGH": 2147483648,
          "SECURITY_ANONYMOUS": null,
          "SECURITY_CONTEXT_TRACKING": null,
          "SECURITY_DELEGATION": null,
          "SECURITY_EFFECTIVE_ONLY": null,
          "SECURITY_IDENTIFICATION": null,
          "SECURITY_IMPERSONATION": null
        }
      },
      "hTemplateFile": {
        "directions": [
          "in",
          "optional"
        ],
        "values": {}
      }
    }
  }
}
```

</details>

## Usage

```
usage: sparse.py [-h] [-o OUTPUT] [--chunk-size CHUNK_SIZE] [--workers WORKERS] [--silent] input_dir

Parse SDK-API Native Function .md files to JSON

positional arguments:
  input_dir             Root content directory to search for nf-*.md files

options:
  -h, --help            show this help message and exit
  -o, --output OUTPUT   Output JSON file path
  --chunk-size CHUNK_SIZE
                        Files per worker chunk
  --workers WORKERS     Number of parallel workers
  --silent              Suppress all output
```

Example invocation:

```python.exe sparse.py -o output.json .\sdk-api\sdk-api-src\content\```

![Expected output.](./media/output.png)

</details>

## What

![A diagram illustrating the process described below.](./media/diagram.png)

The way [sdk-api](https://github.com/MicrosoftDocs/sdk-api) is structured, the relvant markdown files go in their `sdk-api-src/content` folder, which then splits everything up in more folders.

> Sometimes by the respective WinSDK header, sometimes by other criteria.

We glob all the files that start in `nf-` **(Native Function)**, and end in `.md`, in the path mentioned previously, and then we parse them using the [parser](./parser/) Python module we implement.

The files have a general structure:
- they start with a YAML string (which contains a lot of important metadata)
- they contain a function/method header
    - this is where we extract the root JSON object names from
- they *may* contain `-param` subheaders
    - inside, these usually contain a HTML table, in the case of parameters which have a set of defined common values exposed on their documentation page.

Our parser works with the aforementioned facts to extract information. 

## License

[UNLICENSE](./LICENSE)