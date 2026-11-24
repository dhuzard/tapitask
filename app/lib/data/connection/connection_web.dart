import "package:drift/drift.dart";
import "package:drift/wasm.dart";

/// Web: sqlite3 compiled to WebAssembly, persisted in OPFS or IndexedDB
/// (drift picks the best storage the browser supports). `sqlite3.wasm` and
/// `drift_worker.js` are produced next to index.html by
/// `scripts/build_web.sh`.
QueryExecutor openTapitaskConnection() {
  return LazyDatabase(() async {
    final result = await WasmDatabase.open(
      databaseName: "tapitask",
      sqlite3Uri: Uri.parse("sqlite3.wasm"),
      driftWorkerUri: Uri.parse("drift_worker.js"),
    );
    return result.resolvedExecutor;
  });
}
