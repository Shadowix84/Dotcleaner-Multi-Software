# Homebrew cask. To publish: copy to a tap named "homebrew-dotcleaner"
# (github.com/Shadowix84/homebrew-dotcleaner, folder Casks/), then:
#   brew install --cask shadowix84/dotcleaner/dotcleaner
cask "dotcleaner" do
  version "2.7.0"
  sha256 "4c6227cb9307b32e66422fa2b1c30561b39f9e615a01881de1923ff94f61af0b"

  url "https://github.com/Shadowix84/Dotcleaner-Multi-Software/releases/download/v#{version}/Dotcleaner-macOS.dmg"
  name "Dotcleaner"
  desc "Remove macOS junk (._ files, .DS_Store) from SD cards and USB drives"
  homepage "https://shadowix84.github.io/Dotcleaner-Multi-Software/"

  depends_on macos: ">= :big_sur"

  app "Dotcleaner.app"
end
