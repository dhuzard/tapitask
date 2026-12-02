import "package:material_ui/material_ui.dart";

/// Shared launcher mark and two-tone wordmark. Keep one asset across platforms
/// and render the lettering as text for dark mode and constrained toolbars.
class TapitaskBrand extends StatelessWidget {
  final double markSize;
  final double fontSize;

  const TapitaskBrand({
    super.key,
    this.markSize = 30,
    this.fontSize = 22,
  });

  @override
  Widget build(BuildContext context) {
    final dark = Theme.of(context).brightness == Brightness.dark;
    return Semantics(
      label: "Tapitask",
      image: true,
      excludeSemantics: true,
      child: FittedBox(
        fit: BoxFit.scaleDown,
        alignment: AlignmentDirectional.centerStart,
        child: Row(
          mainAxisSize: MainAxisSize.min,
          children: [
            Image.asset(
              "assets/app_icon.png",
              width: markSize,
              height: markSize,
              fit: BoxFit.contain,
              excludeFromSemantics: true,
            ),
            SizedBox(width: markSize * 0.22),
            Text.rich(
              TextSpan(
                children: [
                  TextSpan(
                    text: "Tapi",
                    style: TextStyle(
                      color: dark
                          ? const Color(0xFFF4F6FF)
                          : const Color(0xFF111C3B),
                    ),
                  ),
                  TextSpan(
                    text: "task",
                    style: TextStyle(
                      color: dark
                          ? const Color(0xFF82B1FF)
                          : const Color(0xFF075CE8),
                    ),
                  ),
                ],
              ),
              style: TextStyle(
                fontSize: fontSize,
                fontWeight: FontWeight.w800,
                letterSpacing: -0.5,
              ),
              maxLines: 1,
              softWrap: false,
            ),
          ],
        ),
      ),
    );
  }
}
