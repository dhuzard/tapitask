// Entry point of the drift web worker (compiled to drift_worker.js by
// scripts/build_web.sh). Not part of the Flutter app bundle itself.
import "package:drift/wasm.dart";

void main() => WasmDatabase.workerMainForOpen();
