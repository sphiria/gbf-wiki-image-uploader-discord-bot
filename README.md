# gbf-wiki-image-uploader-discord-bot
Bot frontend for the image uploader script

## setup

1. Install dependencies with uv:
   ```bash
   uv sync
   ```

2. Set required environment variables:
   ```bash
   export DISCORD_TOKEN="your_discord_bot_token"
   export GUILD_ID="your_discord_guild_id"
   export WIKI_USERNAME="your_gbf_wiki_username"
   export WIKI_PASSWORD="your_gbf_wiki_password"
   export USER_AGENT="your_whitelisted_wiki_user_agent"
   ```

3. Optional environment variables:
   ```bash
   export PROXY_URL="http://user:pass@host:port"  # For CDN requests
   export DRY_RUN="true"  # Enable dry-run mode (no actual uploads)
   export ALLOWED_ROLES="Wiki Editor,Wiki Admin"  # Comma-separated list
   ```

## running

Start the bot:
```bash
uv run main.py
```

## usage

See `docs/discord-slash-command-reference.md` for Discord-ready copy you can paste into a server announcement.

Quick overview of the available slash commands:

- `/help command:<optional>` — show a concise overview of all slash commands, or detailed help for one command. The `command` field autocompletes supported slash command names.
- `/imgupload page_type:<type> page_name:<title>` — bulk-upload all images for a wiki page (types: character, character_fs_skin, character_animation, weapon, summon, class, class_skin, skin, npc, story_location, profile_stickers, profile_backgrounds, profile_other_characters, profile_favorite_art, profile_trophies, profile_trinkets, profile_frames, profile_designs, artifact, item, manatura, shield, skill_icons, bullet, advyrnture_gear, advyrnture_pal).
  - `page_type:character` supports `{{Character|style_id=...}}` for explicit styles (`style_id >= 2`). Styled uploads use canonical CDN/wiki filenames with `_st<style_id>` after the variant index (for example `..._01_st2.png`) so they do not overwrite default-style canonicals. Redirect naming is unchanged. Character `profile` images use `npc_profile_<id><index>.png` canonicals, `<Name>_profile*.png` redirects, and categories `[[Category:Character Images]]` then `[[Category:Profile Room Character Images]]`. Character `f_skin` / `s_skin` uploads are excluded from this lighter mode.
  - `page_type:skin` also checks `npc/profile` Profile Room outfit images using skin-style `Npc profile <id><index>.png` canonicals, `<Skin>_(<Character>)_profile*.png` redirects, and categories `[[Category:Outfit Images]]` then `[[Category:Profile Room Outfit Images]]`.
  - `page_type:class_skin` checks gendered `leader/profile/<id>_<id_weapon>_<0|1>_01.png` Profile Room portraits when the matched `{{ClassSkin}}` has `id_weapon`. It uploads `Leader_profile_<id>_<id_weapon>_<0|1>_01.png`, creates weaponless `Leader_profile_<id>_<0|1>_01.png` and `<Skin> (Gran|Djeeta) profile.png` redirects, and applies `[[Category:Outfit Images]]`, `[[Category:Profile Room Images]]`, and `[[Category:Profile Room Outfit Images]]`. Other gendered class-skin families also create their expected canonical-style redirect with `id_weapon` omitted; square handling remains unchanged.
  - `page_type:item` reads every `{{Item}}` template's `id`, `asset_type`, and `name`; downloads from `/assets/item/<asset_type>/s/<id>.jpg` and `/m/<id>.jpg`; uploads as `item_<asset_type>_s/m_<id>.jpg`; creates `<Name>_square.jpg` / `<Name>_icon.jpg` redirects when `name` is present; and tags files with `[[Category:Item Images]]`.
  - `page_type:character_fs_skin` uploads only the character `f_skin` and `s_skin` asset families, including the heavier element-skin suffix coverage.
  - `page_type:character_animation` uploads only animation sheets to the wiki and scripts and the manifest to R2.
  - `page_type:story_location` (shown in Discord as `story location`) uploads the `island_l` location header from `{{MainQuestTabs}}` or `{{EventTabs}}` using `location_id`, creates a redirect from `header_image` when it differs, and keeps duplicate images on the lowest base location id.
  - `page_type:profile_stickers` (shown in Discord as `profile (stickers)`) uploads Profile Room sticker images, square thumbnails, and icons from `{{ProfileRoom/Sticker/Row}}` rows and tags files with `[[Category:Profile Room Images]]` and `[[Category:Profile Room Sticker Images]]`.
  - `page_type:profile_backgrounds` (shown in Discord as `profile (backgrounds)`) uploads Profile Room background images, square thumbnails, and icons from `{{ProfileRoom/Background/Row}}` rows, creates EN redirects, and tags files with `[[Category:Profile Room Images]]` and `[[Category:Profile Room Background Images]]`.
  - `page_type:profile_other_characters` (shown in Discord as `profile (other characters)`) uploads Profile Room other-character images, icons, and squares from `{{ProfileRoom/OtherCharacter/Row}}` rows, creates EN redirects, and tags files with `[[Category:Profile Room Images]]` and `[[Category:Profile Room Other Character Images]]`.
  - `page_type:profile_favorite_art` (shown in Discord as `profile (favorite art)`) uploads Profile Room favorite-art images, square thumbnails, and icons from `{{ProfileRoom/FavoriteArt/Row}}` rows, creates EN redirects, and tags files with `[[Category:Profile Room Images]]` and `[[Category:Profile Room Favorite Art Images]]`.
  - `page_type:profile_trophies` (shown in Discord as `profile (trophies)`) uploads Profile Room trophy images, square thumbnails, and icons from `{{ProfileRoom/RoomTrophy/Row}}` rows, creates EN redirects, and tags files with `[[Category:Profile Room Images]]` and `[[Category:Profile Room Trophy Images]]`.
  - `page_type:profile_trinkets` (shown in Discord as `profile (trinkets)`) uploads Profile Room trinket images, square thumbnails, and icons from `{{ProfileRoom/Trinket/Row}}` rows, creates EN redirects, and tags files with `[[Category:Profile Room Images]]` and `[[Category:Profile Room Trinket Images]]`.
  - `page_type:profile_frames` (shown in Discord as `profile (frames)`) uploads Profile Room color-specific frame images and icons plus shared square thumbnails from `{{ProfileRoom/Frame/Row}}` rows, creates color-disambiguated EN square/icon redirects, and tags files with `[[Category:Profile Room Images]]` and `[[Category:Profile Room Frame Images]]`.
  - `page_type:profile_designs` (shown in Discord as `profile (designs)`) uploads Profile Room color-specific design images and icons plus shared square thumbnails from `{{ProfileRoom/Design/Row}}` rows, creates color-disambiguated EN square/icon redirects, and tags files with `[[Category:Profile Room Images]]` and `[[Category:Profile Room Design Images]]`.
  - `page_type:skill_icons` now supports both `{{Character}}` and `{{Class}}` templates. For `{{Character}}`, it scans `a1_icon`, `a2_icon`, `a3_icon`, `a4_icon`, `a1a_icon`, `a2a_icon`, `a3a_icon`, `a4a_icon`, `a1b_icon`, `a2b_icon`, `a3b_icon`, `a4b_icon`. For `{{Class}}`, it scans `s1_icon`, `s1_master_icon`, `s1_icon2`, `s2_icon`, `s3_icon`, `ex1_icon`, `ex2_icon`, `ex3_icon`, `ex4_icon`, `ex5_icon`, `ex1a_icon`, `ex2a_icon`, `ex3a_icon`, `ex4a_icon`, `umex1_icon`, `umex2_icon`, `umex3_icon`, `umex1a_icon`, `umex2a_icon`, `umex3a_icon`, `sup1_icon`, `sup2_icon`, `sup3_icon`, `sup4_icon`, `master_sup1_icon`, `master_sup2_icon`. Class icon filenames may use underscore or spaced forms such as `Ability_m_1273_1.png`, `Ability m 2149_1.png`, and `Ability s 9 1.jpg`.
  - Profile Room uploads accept `/imgupload filter:<id>` to upload only the row whose `id` exactly matches the filter value; `filter:all` processes the full table.
  - Local CLI equivalent: `uv run python images.py profile <stickers|backgrounds|other_characters|favorite_art|trophies|trinkets|frames|designs> <page name> [--filter <id>]` or `uv run python images.py profile_designs <page name> [--filter <id>]`.
  - Temporary local icon-only helper: add `--icons-only` to a Profile Room CLI command, or run `uv run python images.py profile_icons stickers="Profile Room/Stickers" backgrounds="Profile Room/Backgrounds" ...` with `type=page` pairs.
  - Temporary local character profile-image helper: `uv run python images.py character_profile "<Character Page>"` for one page, or `uv run python images.py character_profiles "<Category>" --resume "<Resume Page>"` to iterate a character category while uploading only `npc/profile` assets.
- `/statusupload status_id:<id or id#> max_iterations:<1-100>` — upload status effect icons (use `#` to iterate sequential IDs, defaults to 10 iterations).
- `/bannerupload banner_id:<campaign id> max_index:<1-50>` — iterate `banner_<id>_<index>.jpg` assets to upload gacha banner variants (default max index 12). `banner_id` may be the bare id, `banner_<id>`, `banner_<id>.png`, or the full CDN URL.
- `/promoupdate promo_type:<suptix> promo_id:<id> end_date:<YYYY-MM-DD> end_time:<HH:MM> link_target:<wiki page>` — update a supported non-draw MainPageDraw promo subtemplate set. `promo_id` may be the bare id, `banner_<id>`, `banner_<id>.png`, or the full CDN URL. This command does not upload the file.
- `/rateup end_date:<YYYY-MM-DD> end_time:<HH:MM> rateups:<Name A|Name B> sparkable:<Name C|Name D>` — update `Template:MainPageDraw/RateUps` and `Template:MainPageDraw/RateUpsEndDate` using required rate-up and sparkable groups for the Main Page draw section.
- `/risingrotation start_date:<YYYY-MM-DD> c2:<Name> c3:<Name?> c4:<Name?> c5:<Name?> c1:<Name?> notes:<text?> week_override:<int?> start_time_override:<HH:MM?> end_date_override:<YYYY-MM-DD?> end_time_override:<HH:MM?>` — insert a new `{{RisingRotation/Row}}` at the top of `Granblue Fantasy Versus: Rising/Rotation`. The bot auto-increments the week from the current top row, defaults start to `11:00 JST`, defaults end to `start_date + 7 days` at `10:59 JST`, and supports free-form character input with autocomplete suggestions.
- `/itemupload item_type:<CDN folder (e.g. article, normal)> item_id:<cdn id> item_name:<display name>` — upload square/icon variants for a single item and create redirects (you can type any folder, but common choices include `article`, `normal`, `recycling`, `skillplus`, `evolution`, `lottery`, `npcaugment`, `set`, `ticket`, `campaign`, `npcarousal`, `memorial`).
- `/enemyupload id:<enemy id>` — upload the S and M variants for an enemy icon (produces canonical `enemy_s_<id>.png`/`enemy_m_<id>.png` plus redirects `enemy_Icon_<id>_S.png` and `enemy_Icon_<id>_M.png`).
- `/eventupload event_id:<event folder id> event_name:<display name> asset_type:<notice|start|guide|trailer_mp3|voice_banner|top|raid_thumb|raid_thumb_collab|raid_thumb_records> max_index:<optional>` — upload event banner assets and create redirects:
  - `notice`: `<event_id>_banner_event_notice_<index>.png` + `banner_<EventName>_notice_<index>.png`
  - `start`: `<event_id>_banner_event_start_<index>.png` + `banner_<EventName>_<index>.png`
  - `guide`: checks `description_event_<index>`, `description_event_<index>_0`, and `description_event_<index>_1` under `img/sp/event/<event_id>/assets/tips/`, trying `.jpg` first and `.png` second for each suffix, continuing on subindex misses and stopping on the first missing base index, then uploads `<event_id>_description_event_<suffix>.<ext>` + `description_<EventName>_<suffix>.<ext>` and includes a copyable redirect-based `<gallery>` block in the summary
  - `trailer_mp3`: uploads `assets_en/sound/voice/<event_id>.mp3` as `<event_id>.mp3`; `event_name` remains required for command consistency but is ignored for naming and no redirect is created
  - `voice_banner`: checks `banner_event_trailer_<index>.png` first and `.jpg` second under `img/sp/banner/events/<event_id>/`, stopping on the first missing base index, then uploads `<event_id>_banner_event_trailer_<index>.<ext>` + `banner_<EventName>_trailer_<index>.<ext>`
  - `top`: uploads `img/sp/event/<event_id>/assets/teaser/event_teaser_top.jpg` as `<event_id>_top.jpg` + `<EventName>_top.jpg`
  - `raid_thumb`: `summon_qm_<event_id>_vhard.png` + `BattleRaid_<EventName>_Very_Hard.png`, `summon_qm_<event_id>_vhard_1.png` + `BattleRaid_<EventName>_Very_Hard2.png` (also `BattleRaid_<EventName>_Very_Hard_2.png`), `summon_qm_<event_id>_vhard_2.png` + `BattleRaid_<EventName>_Very_Hard3.png` (also `BattleRaid_<EventName>_Very_Hard_3.png`), `summon_qm_<event_id>_ex.png` + `BattleRaid_<EventName>_Extreme.png`, `summon_qm_<event_id>_ex_1.png` + `BattleRaid_<EventName>_Extreme2.png` (also `BattleRaid_<EventName>_Extreme_2.png`), `summon_qm_<event_id>_ex_2.png` + `BattleRaid_<EventName>_Extreme3.png` (also `BattleRaid_<EventName>_Extreme_3.png`), `summon_<event_id>_high.png` + `BattleRaid_<EventName>_Impossible.png`, `summon_qm_<event_id>_high_1.png` + `BattleRaid_<EventName>_Impossible2.png` (also `BattleRaid_<EventName>_Impossible 2.png`), `summon_qm_<event_id>_high_2.png` + `BattleRaid_<EventName>_Impossible3.png` (also `BattleRaid_<EventName>_Impossible 3.png`), `qm_<event_id>_hell.png` + `BattleRaid_<EventName>_Nightmare.png`, `quest_assets_<event_id>_free_proud.png` + `BattleRaid_<EventName>_Proud.png`, `quest_assets_<event_id>_free_proud_1.png` + `BattleRaid_<EventName>_Proud2.png` (also `BattleRaid_<EventName>_Proud_2.png`), and `quest_assets_<event_id>_free_proud_2.png` + `BattleRaid_<EventName>_Proud3.png` (also `BattleRaid_<EventName>_Proud_3.png`)
  - `raid_thumb_collab`: uploads `img/sp/quest/assets/<event_id>_maniac_1.png` as `quest_assets_<event_id>_maniac_1.png` + `BattleRaid_<EventName>_Maniac.png`, `img/sp/quest/assets/<event_id>_maniac_2.png` as `quest_assets_<event_id>_maniac_2.png` + `BattleRaid_<EventName>_Maniac2.png` (also `BattleRaid_<EventName>_Maniac_2.png`), `img/sp/quest/assets/<event_id>_ex_1.png` as `quest_assets_<event_id>_ex_1.png` + `BattleRaid_<EventName>_Solo_Extreme.png`, `img/sp/quest/assets/<event_id>_ex_2.png` as `quest_assets_<event_id>_ex_2.png` + `BattleRaid_<EventName>_Solo_ExtremePlus.png`, `img/sp/quest/assets/<event_id>_vhard.png` as `quest_assets_<event_id>_vhard.png` + `BattleRaid <EventName> Solo Very Hard.png`, `img/sp/quest/assets/<event_id>_hell.png` as `quest_assets_<event_id>_hell.png` + `BattleRaid <EventName> Nightmare.png`, `img/sp/quest/assets/<event_id>_hell_1.png` as `quest_assets_<event_id>_hell_1.png` + `BattleRaid <EventName> Nightmare60.png`, `img/sp/quest/assets/<event_id>_hell_2.png` as `quest_assets_<event_id>_hell_2.png` + `BattleRaid <EventName> Nightmare100.png`, `img/sp/quest/assets/<event_id>_hell_3.png` as `quest_assets_<event_id>_hell_3.png` + `BattleRaid <EventName> Nightmare120.png`, `img/sp/quest/assets/<event_id>_group_multi.png` as `quest_assets_<event_id>_group_multi.png` + `BattleRaid_<EventName>_Raid_Thumb.png`, `img/sp/quest/assets/<event_id>_group_1.png` as `quest_assets_<event_id>_group_1.png` + `BattleRaid_<EventName>_Solo_Thumb.png`, `img/sp/quest/assets/<event_id>_vhard_multi.png` as `quest_assets_<event_id>_vhard_multi.png` + `BattleRaid <EventName> Raid Very Hard.png`, `img/sp/quest/assets/<event_id>_ex_multi_1.png` as `quest_assets_<event_id>_ex_multi_1.png` + `BattleRaid <EventName> Raid Extreme.png`, and `img/sp/quest/assets/<event_id>_ex_multi_2.png` as `quest_assets_<event_id>_ex_multi_2.png` + `BattleRaid <EventName> Raid ExtremePlus.png`
  - `raid_thumb_records`: uploads `img/sp/quest/assets/free/<event_id>_vhard.png` as `quest_assets_free_<event_id>_vhard.png` + `BattleRaid <EventName> Very Hard.png`, `img/sp/quest/assets/free/<event_id>_ex.png` as `quest_assets_free_<event_id>_ex.png` + `BattleRaid <EventName> Extreme.png`, `img/sp/quest/assets/free/<event_id>_high.png` as `quest_assets_free_<event_id>_high.png` + `BattleRaid <EventName> Impossible.png`, `img/sp/quest/assets/free/<event_id>_hell100.png` as `quest_assets_free_<event_id>_hell100.png` + `BattleRaid <EventName> Nightmare 100.png`, and `img/sp/quest/assets/free/<event_id>_hell150.png` as `quest_assets_free_<event_id>_hell150.png` + `BattleRaid <EventName> Nightmare 150.png`
- `/synccommands` — admin-only utility to force a guild/global slash-command sync if Discord stops showing new commands.


## Character animation uploads

Use `/imgupload page_type:character_animation page_name:<Character page>` or
`python images.py character_animation "Character page"` to upload animations separately.
The `character`, `character_full`, category, profile, and FS skin scans skip animations.
Discord shows up to 25 page types at once. Type part of a name to find any type,
including `artifact`.

- Reads the NPC `id` and `style_id` from `{{Character}}` and probes the game CDN for
  animation manifests, then follows their spritesheet filenames. No third-party
  animation index or viewer is queried.
- Downloads game JS, asset manifests and PNGs through `PROXY_URL` only.
- Uploads exact canonical spritesheet files through the existing wiki login/API.
  Matching SHA-1 hashes are skipped. Changed CDN PNGs, including compression-only
  changes, become new wiki revisions at the same title. No redirects, moves or deletions.
- Updates changed registered JS at `anim/<npc-id>/<asset>.js` in R2 without backups.
  The bot skips identical objects and writes `manifest.json` last. It stops before
  publication if the existing manifest is invalid or would lose a variant.
  Earlier successful writes remain if a later upload fails.
- `DRY_RUN=true` prepares and reports the animation package without wiki/R2 writes
  and does not require R2 credentials. Game downloads still require the proxy.
- Missing required game assets are reported as failures;
  no incomplete new manifest is published.

Configure `R2_ENDPOINT_URL`, `R2_BUCKET`, and `R2_API_TOKEN` in the deployment
secrets/environment, or a local `.env.r2` file (`R2_ENV_FILE` overrides its path).
Environment variables take priority. The R2 endpoint is the account S3 endpoint,
for example `https://<account-id>.r2.cloudflarestorage.com`, not the public CDN URL.
Wiki credentials remain `WIKI_USERNAME`, `WIKI_PASSWORD`, and `USER_AGENT`.
External asset downloads and proxy checks use `BROWSER_USER_AGENT` from
`http_settings.py`. Changing `USER_AGENT` affects wiki/R2 requests only; it does
not change the browser identity used for game downloads.
R2/Cloudflare requests do not use the game proxy. Do not commit credential files.

Discovery uses bounded standard game filename patterns: appearances 01–04,
common form suffixes, the page's explicit style, charge-attack effect suffixes,
and skill effect slots 01–20. Gaps do not terminate the scan. HTTP 404 means a
candidate is absent; proxy/authentication/network failures abort rather than being
mistaken for absence. Existing downloaded manifests/scripts are reused during
preparation. Explicit `.js` references are followed with a dependency limit.

The public game CDN has no complete NPC-to-effect listing. Unreferenced shared
weapon hit effects and nonstandard names cannot be inferred reliably; unresolved
hit effects are reported and left unset. New naming patterns require extending
the probes.
The upload summary includes sheets/scripts uploaded, updated, existing, and planned counts
and the final manifest status. If an animation upload fails, Discord shows the
completed counts and manifest status alongside the error details.

Restart or redeploy the bot to sync page type autocomplete. Use `/synccommands` if the command definition is stale.
