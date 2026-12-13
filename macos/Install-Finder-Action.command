#!/bin/sh
# Adds "Clean with Dotcleaner" to the right-click menu of Finder (Quick Actions / Services):
# right-click a card, a USB drive or a folder, then Quick Actions > Clean with Dotcleaner.
# It cleans the macOS junk files, then ejects the drive. Nothing else on the drive is touched.
#
# Run it once (double-click). It does not need the app, only the dotcleaner.sh next to it.
# To remove it: delete "Clean with Dotcleaner.workflow" from ~/Library/Services and the
# "Dotcleaner" folder from ~/Library/Application Support.
set -eu

HERE=$(cd "$(dirname "$0")" && pwd)
APPDIR="$HOME/Library/Application Support/Dotcleaner"
SERVICES="$HOME/Library/Services"
WF="$SERVICES/Clean with Dotcleaner.workflow"

[ -f "$HERE/dotcleaner.sh" ] || { echo "dotcleaner.sh not found next to this file."; exit 1; }

mkdir -p "$APPDIR" "$WF/Contents"
cp "$HERE/dotcleaner.sh" "$APPDIR/dotcleaner.sh"
chmod 755 "$APPDIR/dotcleaner.sh"

cat > "$WF/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>NSServices</key>
	<array>
		<dict>
			<key>NSBackgroundColorName</key>
			<string>background</string>
			<key>NSIconName</key>
			<string>NSActionTemplate</string>
			<key>NSMenuItem</key>
			<dict>
				<key>default</key>
				<string>Clean with Dotcleaner</string>
			</dict>
			<key>NSMessage</key>
			<string>runWorkflowAsService</string>
			<key>NSRequiredContext</key>
			<dict>
				<key>NSApplicationIdentifier</key>
				<string>com.apple.finder</string>
			</dict>
			<key>NSSendFileTypes</key>
			<array>
				<string>public.folder</string>
			</array>
		</dict>
	</array>
</dict>
</plist>
PLIST

cat > "$WF/Contents/document.wflow" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>AMApplicationBuild</key>
	<string>523</string>
	<key>AMApplicationVersion</key>
	<string>2.10</string>
	<key>AMDocumentVersion</key>
	<string>2</string>
	<key>actions</key>
	<array>
		<dict>
			<key>action</key>
			<dict>
				<key>AMAccepts</key>
				<dict>
					<key>Container</key>
					<string>List</string>
					<key>Optional</key>
					<true/>
					<key>Types</key>
					<array>
						<string>com.apple.cocoa.string</string>
					</array>
				</dict>
				<key>AMActionVersion</key>
				<string>2.0.3</string>
				<key>AMApplication</key>
				<array>
					<string>Automator</string>
				</array>
				<key>AMParameterProperties</key>
				<dict>
					<key>COMMAND_STRING</key>
					<dict/>
					<key>CheckedForUserDefaultShell</key>
					<dict/>
					<key>inputMethod</key>
					<dict/>
					<key>shell</key>
					<dict/>
					<key>source</key>
					<dict/>
				</dict>
				<key>AMProvides</key>
				<dict>
					<key>Container</key>
					<string>List</string>
					<key>Types</key>
					<array>
						<string>com.apple.cocoa.string</string>
					</array>
				</dict>
				<key>ActionBundlePath</key>
				<string>/System/Library/Automator/Run Shell Script.action</string>
				<key>ActionName</key>
				<string>Run Shell Script</string>
				<key>ActionParameters</key>
				<dict>
					<key>COMMAND_STRING</key>
					<string>DC="$HOME/Library/Application Support/Dotcleaner/dotcleaner.sh"
for d in "$@"; do
  name=$(basename "$d")
  last=$(sh "$DC" -y -e "$d" 2&gt;/dev/null | tail -n 1)
  /usr/bin/osascript -e "display notification \"$last\" with title \"Dotcleaner\" subtitle \"$name\""
done</string>
					<key>CheckedForUserDefaultShell</key>
					<true/>
					<key>inputMethod</key>
					<integer>1</integer>
					<key>shell</key>
					<string>/bin/sh</string>
					<key>source</key>
					<string></string>
				</dict>
				<key>BundleIdentifier</key>
				<string>com.apple.RunShellScript</string>
				<key>CFBundleVersion</key>
				<string>2.0.3</string>
				<key>CanShowSelectedItemsWhenRun</key>
				<false/>
				<key>CanShowWhenRun</key>
				<true/>
				<key>Category</key>
				<array>
					<string>AMCategoryUtilities</string>
				</array>
				<key>Class Name</key>
				<string>RunShellScriptAction</string>
				<key>InputUUID</key>
				<string>6A3C2B1E-4D5F-4A60-9B7C-1E2F3A4B5C6D</string>
				<key>Keywords</key>
				<array>
					<string>Shell</string>
					<string>Script</string>
				</array>
				<key>OutputUUID</key>
				<string>7B4D3C2F-5E60-4B71-8C8D-2F304B5C6D7E</string>
				<key>UUID</key>
				<string>8C5E4D30-6F71-4C82-9D9E-30415C6D7E8F</string>
				<key>UnlocalizedApplications</key>
				<array>
					<string>Automator</string>
				</array>
				<key>arguments</key>
				<dict/>
				<key>isViewVisible</key>
				<true/>
				<key>location</key>
				<string>309.000000:253.000000</string>
				<key>nibPath</key>
				<string>/System/Library/Automator/Run Shell Script.action/Contents/Resources/Base.lproj/main.nib</string>
			</dict>
			<key>isViewVisible</key>
			<true/>
		</dict>
	</array>
	<key>connectors</key>
	<dict/>
	<key>workflowMetaData</key>
	<dict>
		<key>serviceInputTypeIdentifier</key>
		<string>com.apple.Automator.fileSystemObject</string>
		<key>serviceOutputTypeIdentifier</key>
		<string>com.apple.Automator.nothing</string>
		<key>serviceProcessesInput</key>
		<integer>0</integer>
		<key>workflowTypeIdentifier</key>
		<string>com.apple.Automator.servicesMenu</string>
	</dict>
</dict>
</plist>
PLIST

# Check that both files are valid property lists (plutil is part of macOS).
if command -v plutil >/dev/null 2>&1; then
  plutil -lint "$WF/Contents/Info.plist" "$WF/Contents/document.wflow" >/dev/null || {
    echo "The action files look wrong, removing them."; rm -rf "$WF"; exit 1; }
fi
/System/Library/CoreServices/pbs -update 2>/dev/null || true

echo
echo "Done. In Finder, right-click an SD card or a folder > Quick Actions > Clean with Dotcleaner."
echo "If it is not in the menu: System Settings > Keyboard > Keyboard Shortcuts > Services >"
echo "Files and Folders > tick \"Clean with Dotcleaner\"."
