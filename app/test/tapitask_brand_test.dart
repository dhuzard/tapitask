import "package:flutter_test/flutter_test.dart";
import "package:material_ui/material_ui.dart";
import "package:tapitask/ui/tapitask_brand.dart";

void main() {
  for (final brightness in Brightness.values) {
    testWidgets("Tapitask branding fits a narrow toolbar ($brightness)",
        (tester) async {
      await tester.pumpWidget(MaterialApp(
        theme: ThemeData(brightness: brightness),
        home: const Scaffold(
          body: Center(
            child: SizedBox(width: 90, child: TapitaskBrand()),
          ),
        ),
      ));
      await tester.pumpAndSettle();

      final mark = tester.widget<Image>(find.byType(Image));
      expect((mark.image as AssetImage).assetName, "assets/app_icon.png");
      expect(find.text("Tapitask"), findsOneWidget);
      expect(tester.takeException(), isNull);
    });
  }

  testWidgets("Login-sized brand retains its name and icon", (tester) async {
    await tester.pumpWidget(const MaterialApp(
      home: Scaffold(
        body: Center(
          child: TapitaskBrand(markSize: 64, fontSize: 40),
        ),
      ),
    ));
    await tester.pumpAndSettle();
    expect(find.text("Tapitask"), findsOneWidget);
    expect(tester.widget<Image>(find.byType(Image)).width, 64);
    expect(tester.takeException(), isNull);
  });
}
