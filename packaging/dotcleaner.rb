# Homebrew cask. To publish: copy to a tap named "homebrew-dotcleaner"
# (github.com/Shadowix84/homebrew-dotcleaner, folder Casks/), then:
#   brew install --cask shadowix84/dotcleaner/dotcleaner
cask "dotcleaner" do
  version "2.8.1"
  sha256 "68dd94106b0fe818599232e3ff09e45abd4df09a8bb16a961e0e3fe05ead8180"

  url "https://github.com/Shadowix84/Dotcleaner-Multi-Software/releases/download/v#{version}/Dotcleaner-macOS.dmg"
  name "Dotcleaner"
  desc "Remove macOS junk (._ files, .DS_Store) from SD cards and USB drives"
  homepage "https://shadowix84.github.io/Dotcleaner-Multi-Software/"

  depends_on macos: ">= :big_sur"

  app "Dotcleaner.app"
end
