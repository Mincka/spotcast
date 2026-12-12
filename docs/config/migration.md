# Migrating from fondberg/spotcast

This repository is the maintained continuation of [fondberg/spotcast](https://github.com/fondberg/spotcast). Your Spotcast configuration belongs to the `spotcast` integration, not to the repository it was downloaded from, so switching keeps your accounts, entities and automations. Do **not** delete Spotcast under *Settings > Devices & services*: that is what would erase them.

## Switching to this repository

1. Delete the `custom_components/spotcast` folder in your Home Assistant configuration directory.
2. Restart Home Assistant. Spotcast fails to load during this boot, that's expected.
3. Install Spotcast from the [Marketplace](../../README.md#installation).
4. Restart Home Assistant again.

Since Home Assistant 2026.11, the restart in step 2 matters: the Marketplace only notices the old folder is gone when Home Assistant starts. Until then, installing Spotcast fails with *"The spotcast directory belongs to fondberg/spotcast"*.

fondberg/spotcast has been removed from the catalog, so Home Assistant may show a repair saying so and pointing to its Marketplace page to uninstall it. Follow the steps above instead: the Marketplace refuses to uninstall it while Spotcast is set up, and asks you to delete Spotcast under *Settings > Devices & services*, which would erase your configuration.

## Coming from v4 or v5

After switching, you also need to set Spotcast up again. These versions signed in with the `sp_dc`/`sp_key` browser cookies, which no longer works since Spotify changed its authentication. v6 uses a setup flow instead, see the [configuration guide](./spotcast_configuration.md).

If your automations still use `spotcast.start`, replace it with [`spotcast.play_media`](../services/play_media.md) or one of the other [actions](../../README.md#actions). `spotcast.play_category` was removed.
