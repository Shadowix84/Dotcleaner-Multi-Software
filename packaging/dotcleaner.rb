# Homebrew cask. To publish: copy to a tap named "homebrew-dotcleaner"
# (github.com/Shadowix84/homebrew-dotcleaner, folder Casks/), then:
#   brew install --cask shadowix84/dotcleaner/dotcleaner
cask "dotcleaner" do
  version "2.6.2"
  sha256 "373951188a191618734926a321aed412bb917c46a3abe3dec37fc0af08ad5e65"

  url "https://github.com/Shadowix84/Dotcleaner-Multi-Software/releases/download/v#{version}/Dotcleaner-macOS.dmg"
  name "Dotcleaner"
  desc "Remove macOS junk (._ files, .DS_Store) from SD cards and USB drives"
  homepage "https://shadowix84.github.io/Dotcleaner-Multi-Software/"

  depends_on macos: ">= :big_sur"

  app "Dotcleaner.app"
end
