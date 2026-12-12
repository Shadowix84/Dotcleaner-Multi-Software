# Homebrew cask. To publish: copy to a tap named "homebrew-dotcleaner"
# (github.com/Shadowix84/homebrew-dotcleaner, folder Casks/), then:
#   brew install --cask shadowix84/dotcleaner/dotcleaner
cask "dotcleaner" do
  version "2.6.0"
  sha256 "92550fcecd95c3f1200abb8c8b5d484ba22b7eeef47d11177ecf397b967f99da"

  url "https://github.com/Shadowix84/Dotcleaner-Multi-Software/releases/download/v#{version}/Dotcleaner-macOS.dmg"
  name "Dotcleaner"
  desc "Remove macOS junk (._ files, .DS_Store) from SD cards and USB drives"
  homepage "https://shadowix84.github.io/Dotcleaner-Multi-Software/"

  depends_on macos: ">= :big_sur"

  app "Dotcleaner.app"
end
