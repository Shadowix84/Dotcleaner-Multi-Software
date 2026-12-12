# Homebrew cask. To publish: copy to a tap named "homebrew-dotcleaner"
# (github.com/Shadowix84/homebrew-dotcleaner, folder Casks/), then:
#   brew install --cask shadowix84/dotcleaner/dotcleaner
cask "dotcleaner" do
  version "2.8.0"
  sha256 "05c98bb07d5bd6497bf80d1c099f00123d6b1526671d8ce4e5b2203ebeee0520"

  url "https://github.com/Shadowix84/Dotcleaner-Multi-Software/releases/download/v#{version}/Dotcleaner-macOS.dmg"
  name "Dotcleaner"
  desc "Remove macOS junk (._ files, .DS_Store) from SD cards and USB drives"
  homepage "https://shadowix84.github.io/Dotcleaner-Multi-Software/"

  depends_on macos: ">= :big_sur"

  app "Dotcleaner.app"
end
