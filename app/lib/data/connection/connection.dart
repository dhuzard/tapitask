// Platform-specific database connection: native SQLite file on
// Windows/Android/Linux, sqlite3 WebAssembly (OPFS/IndexedDB) on the web.
export "connection_native.dart"
    if (dart.library.js_interop) "connection_web.dart";
