# Kasper S Nielsen's Lyrion plugins

One repository URL for all of my Lyrion Music Server plugins.

## Install

In Lyrion: **Settings → Manage Plugins**, add this URL under *Additional Repositories*, then restart the server:

```
https://raw.githubusercontent.com/macsatcom/lyrion-plugins/main/repo.xml
```

## Included plugins

| Plugin | Repository |
|---|---|
| DAB Radio | [Lyrion_DAB_Radio](https://github.com/macsatcom/Lyrion_DAB_Radio) |
| FM Radio | [Lyrion_FM_Radio](https://github.com/macsatcom/Lyrion_FM_Radio) |
| TEF FM Radio | [Lyrion_TEF_FM_Radio](https://github.com/macsatcom/Lyrion_TEF_FM_Radio) |
| Spotty Ice | [LyrionSpottyIce](https://github.com/macsatcom/LyrionSpottyIce) |
| Danske radiostationer | [lyrion-dansk-radio](https://github.com/macsatcom/lyrion-dansk-radio) |
| DR Podcasts | [lms-plugin-dr-podcasts](https://github.com/macsatcom/lms-plugin-dr-podcasts) |
| SBRadio | [SBRadio](https://github.com/macsatcom/SBRadio) |
| YouSee/Telmore Musik | [Lyrion_Yousee_Musik](https://github.com/macsatcom/Lyrion_Yousee_Musik) |
| Lyrion MQTT | [Lyrion_MQTT](https://github.com/macsatcom/Lyrion_MQTT) |

## How it works

`repo.xml` is generated; don't edit it by hand. Every 6 hours (or on demand via *Actions → Build combined repo.xml → Run workflow*) a GitHub Action downloads each plugin's own repo.xml listed in `sources.txt` and merges their `<plugin>` entries unchanged. A new plugin release therefore shows up here automatically once that plugin's own repo.xml is updated.

If a source can't be fetched, its previous entry is kept and the run shows a warning.

### Adding a plugin

Add its repo.xml URL to `sources.txt` and push. Either the raw file in the repo or a release asset works:

```
https://raw.githubusercontent.com/macsatcom/<repo>/main/repo.xml
https://github.com/macsatcom/<repo>/releases/latest/download/repo.xml
```

### Running locally

```
python -m unittest -v
python build_repo.py
```
