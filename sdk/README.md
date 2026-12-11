# Developer SDK v1.2.0

See [Developer API](../docs/sdk.md) for installation, three operation contracts, CLI, lifecycle and examples. Node/Python packages bundle contextual model. Other language ports implement fold only.

# SDK integration
All ports implement SPEC.md. Source packages are not yet registered. JS: Node 18+ or modern browser, Python 3.9+, Rust edition 2021, .NET 8, Java 11+, Kotlin/JVM, Go 1.22+, PHP 8 + intl, Ruby 3, R + stringi, Swift 5.9+. R strings cannot contain embedded NUL; Swift String may repair invalid input before fold; those adapter limitations are outside the core scalar contract. Runtime Unicode versions may differ. For other languages use the C ABI or port the JSON mapping and NFC. 
## Native C/C++
```sh
cargo build --release --manifest-path sdk/rust/Cargo.toml
cc -I sdk/c sdk/c/example.c -L sdk/rust/target/release -llongfold -o example
LD_LIBRARY_PATH=sdk/rust/target/release ./example
```
On macOS set DYLD_LIBRARY_PATH if needed; on Windows use the generated DLL and matching import library/toolchain. Query the required size, allocate, call again; output is not NUL-terminated. Never pass invalid pointers. 
## Additional ports
C# build with dotnet build sdk/csharp; Java javac -encoding UTF-8 sdk/java/LongFold.java; Kotlin kotlinc sdk/kotlin/LongFold.kt; PHP requires ext-intl; R install.packages("stringi"); Swift swiftc -emit-library sdk/swift/LongFold.swift. Tests beyond JS/Python/Rust/Go need additional harnesses; check runtime NFC and GOLD before certification.
