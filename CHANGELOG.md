# Changelog

## [0.95.0](https://github.com/mandakan/splitsmith/compare/v0.94.0...v0.95.0) (2026-12-28)


### Features

* **export:** line a moment in the song up with a beep, and hear it ([#1828](https://github.com/mandakan/splitsmith/issues/1828)) ([45f2365](https://github.com/mandakan/splitsmith/commit/45f23655586de3e04d51ae3dccfb1bf6f0bfa892))


### Refactors

* **export:** build the composition apart from the render, and plan from it ([#1826](https://github.com/mandakan/splitsmith/issues/1826)) ([747ab5e](https://github.com/mandakan/splitsmith/commit/747ab5e161b3aabccdb7f8a2530e9a52bdac2f03))

## [0.94.0](https://github.com/mandakan/splitsmith/compare/v0.93.1...v0.94.0) (2026-12-28)


### Features

* **export:** put your own music on the match video ([#1823](https://github.com/mandakan/splitsmith/issues/1823)) ([52c878a](https://github.com/mandakan/splitsmith/commit/52c878a919f81f72958f4a22d864d536b1dd792c))
* **export:** your own music on a compare grid ([#1824](https://github.com/mandakan/splitsmith/issues/1824)) ([bf55fd8](https://github.com/mandakan/splitsmith/commit/bf55fd8d90169f95fa8e21665250628010427acc))
* mix your own music into a rendered match video ([#1822](https://github.com/mandakan/splitsmith/issues/1822)) ([e2efee7](https://github.com/mandakan/splitsmith/commit/e2efee791525e8137c3dda4a2958c81596580ef7))


### Documentation

* design for music on an export ([#1820](https://github.com/mandakan/splitsmith/issues/1820)) ([2bb5ea6](https://github.com/mandakan/splitsmith/commit/2bb5ea6165e9966b58f423b42324c2223c40d387))

## [0.93.1](https://github.com/mandakan/splitsmith/compare/v0.93.0...v0.93.1) (2026-12-26)


### Bug Fixes

* **cli:** the second timing pass never reorders shots ([#1818](https://github.com/mandakan/splitsmith/issues/1818)) ([2096a70](https://github.com/mandakan/splitsmith/commit/2096a70f75419c1583d21da91eb279061480dea2))

## [0.93.0](https://github.com/mandakan/splitsmith/compare/v0.92.0...v0.93.0) (2026-12-26)


### Features

* **coach:** mark a shot as a make-up ([#1815](https://github.com/mandakan/splitsmith/issues/1815)) ([e020350](https://github.com/mandakan/splitsmith/commit/e020350d0269a5e25c502c2a08daf1429a98df2d))
* **footage-sort:** suggest a stage from the length of the run ([#1816](https://github.com/mandakan/splitsmith/issues/1816)) ([149f2ec](https://github.com/mandakan/splitsmith/commit/149f2ec7b18beb0f9d781d5ffa885355948cd69d))
* **ui:** your time across matches ([#1817](https://github.com/mandakan/splitsmith/issues/1817)) ([fa107a3](https://github.com/mandakan/splitsmith/commit/fa107a3e343ec6508c6c853231073bed2efd9780))


### Documentation

* README for people who shoot, with direct download links and the squad grid ([#1812](https://github.com/mandakan/splitsmith/issues/1812)) ([f1831a3](https://github.com/mandakan/splitsmith/commit/f1831a33fd80ea5a66b0899d4586c6ba8c38b481))
* **site:** download buttons first, terminal commands folded away ([#1814](https://github.com/mandakan/splitsmith/issues/1814)) ([f87a60e](https://github.com/mandakan/splitsmith/commit/f87a60e7c5db0499eee929dcec859cfdc57654e9))

## [0.92.0](https://github.com/mandakan/splitsmith/compare/v0.91.0...v0.92.0) (2026-12-26)


### Features

* **create:** guide the user to the results PDF when Scoreboard cannot help ([#1811](https://github.com/mandakan/splitsmith/issues/1811)) ([c45f817](https://github.com/mandakan/splitsmith/commit/c45f8179fbac2480caeeb970d7f243af17a01541))


### Bug Fixes

* **export:** no hand-entered marker on stage times in videos ([#1809](https://github.com/mandakan/splitsmith/issues/1809)) ([2de8bfa](https://github.com/mandakan/splitsmith/commit/2de8bfa428ef8b54a2c96fb79d4b373175538903))
* **import:** read results PDFs with unnamed stages and PCC Optics ([#1808](https://github.com/mandakan/splitsmith/issues/1808)) ([2f71e06](https://github.com/mandakan/splitsmith/commit/2f71e06d828e1042b362b2d6977e2ad301fb0eba))


### Documentation

* **spec:** guide the user to the results PDF ([#1810](https://github.com/mandakan/splitsmith/issues/1810)) ([8abfab1](https://github.com/mandakan/splitsmith/commit/8abfab1a1e6e2d60f7c993d7b6407eec50862355))


### Build / CI

* **deps-dev:** bump transformers from 5.17.0 to 5.25.0 ([#1803](https://github.com/mandakan/splitsmith/issues/1803)) ([cef7c4b](https://github.com/mandakan/splitsmith/commit/cef7c4b2ae6edf40b064a3c01f97db4acf689548))
* **deps:** patch http-cache-semantics in the desktop lockfile ([#1806](https://github.com/mandakan/splitsmith/issues/1806)) ([4f1dcff](https://github.com/mandakan/splitsmith/commit/4f1dcffd638a2cecc498ca31205feef62dfc130f))

## [0.91.0](https://github.com/mandakan/splitsmith/compare/v0.90.1...v0.91.0) (2026-12-23)


### Features

* **beep:** take candidates from the timer's tonal line ([#1804](https://github.com/mandakan/splitsmith/issues/1804)) ([0690f6d](https://github.com/mandakan/splitsmith/commit/0690f6d699fbb2f5a29ee44a1a9e8e6ba59b6064))

## [0.90.1](https://github.com/mandakan/splitsmith/compare/v0.90.0...v0.90.1) (2026-12-20)


### Bug Fixes

* **create:** say why Create is disabled, and only block a folder that exists there ([#1802](https://github.com/mandakan/splitsmith/issues/1802)) ([b77ad66](https://github.com/mandakan/splitsmith/commit/b77ad668b602bdc86692813f90b84af699e57f00))
* **desktop:** release.sh unlocks its own signing keychain and proves it signs ([#1800](https://github.com/mandakan/splitsmith/issues/1800)) ([c4a7cf9](https://github.com/mandakan/splitsmith/commit/c4a7cf97d2414b5645a2c4ef2325d20675ce05c2))

## [0.90.0](https://github.com/mandakan/splitsmith/compare/v0.89.0...v0.90.0) (2026-12-20)


### Features

* **create:** folder picker, remembered folder and results PDF import on manual setup ([#1792](https://github.com/mandakan/splitsmith/issues/1792)) ([61987e4](https://github.com/mandakan/splitsmith/commit/61987e47f30606485fcc636cb9decfd3bc73cccf))
* **hosted:** a desktop mirror runs no hosted compute but its audit audio ([#1777](https://github.com/mandakan/splitsmith/issues/1777)) ([dfd69c0](https://github.com/mandakan/splitsmith/commit/dfd69c0e31ac36492d2b8bbc98a6af491aa4c1ae))
* **lab:** masked speech regions and the speech review stamp ([#1783](https://github.com/mandakan/splitsmith/issues/1783)) ([14e42b9](https://github.com/mandakan/splitsmith/commit/14e42b99b2d3bd4d0adf43b375a9f4e0ae5470b5))
* **lab:** review a fixture's speech masks on its page ([#1784](https://github.com/mandakan/splitsmith/issues/1784)) ([a87bcec](https://github.com/mandakan/splitsmith/commit/a87bcec2e2503deb8259cb18bba456a622ea2a36))
* **lab:** speech mask proposals for fixture audio ([#1782](https://github.com/mandakan/splitsmith/issues/1782)) ([d5a7413](https://github.com/mandakan/splitsmith/commit/d5a7413bf92c855df2427e89bcaf81e0cedf330d))
* **overview:** show one notice at a time ([#1799](https://github.com/mandakan/splitsmith/issues/1799)) ([4ab19dc](https://github.com/mandakan/splitsmith/commit/4ab19dc8894b4a56f74362cf06570d38b0396ff6))
* **ui:** copy pass, say less and say where to look ([#1798](https://github.com/mandakan/splitsmith/issues/1798)) ([be91d30](https://github.com/mandakan/splitsmith/commit/be91d307773874c315691f6326b950f992ada7a4))


### Bug Fixes

* **desktop:** let launch-check.sh's cleanup wait for the app tree ([#1774](https://github.com/mandakan/splitsmith/issues/1774)) ([b07558e](https://github.com/mandakan/splitsmith/commit/b07558e5c51759491a7adf8648a16ecdbff3f1af))


### Documentation

* **site:** name Windows in the install step ([#1776](https://github.com/mandakan/splitsmith/issues/1776)) ([6c4986c](https://github.com/mandakan/splitsmith/commit/6c4986ca54f9bbfa970015e20f21a9e1b4744aef))


### Build / CI

* **deps-dev:** bump vite from 6.4.4 to 6.4.5 in /src/splitsmith/ui_static ([#1786](https://github.com/mandakan/splitsmith/issues/1786)) ([64a62b3](https://github.com/mandakan/splitsmith/commit/64a62b3c1fd142aa2b332fa1a3dd75f6f484d114))
* **deps-dev:** bump vite from 8.3.5 to 8.3.7 in /desktop ([#1789](https://github.com/mandakan/splitsmith/issues/1789)) ([eb35698](https://github.com/mandakan/splitsmith/commit/eb3569849665c68dd770cd0b15da702ecd61161f))
* **deps:** bump filelock from 3.29.0 to 4.2.1 ([#1722](https://github.com/mandakan/splitsmith/issues/1722)) ([02ff82e](https://github.com/mandakan/splitsmith/commit/02ff82e183033658506996be6bd9cf22f6629288))
* **deps:** bump filelock from 4.2.1 to 4.3.0 ([#1788](https://github.com/mandakan/splitsmith/issues/1788)) ([0e86ff3](https://github.com/mandakan/splitsmith/commit/0e86ff3769e8359230173f0911ce9396a941c022))
* **deps:** bump msgpack from 1.2.1 to 1.2.3 ([#1769](https://github.com/mandakan/splitsmith/issues/1769)) ([c637dad](https://github.com/mandakan/splitsmith/commit/c637dad8cd81a61ef451fe29142c69581ac10672))
* **deps:** bump setuptools from 83.0.0 to 84.1.0 ([#1721](https://github.com/mandakan/splitsmith/issues/1721)) ([48606e2](https://github.com/mandakan/splitsmith/commit/48606e2b4e799f263132623256297c37b21ccdb5))
* **deps:** patch react-router, vite, cross-spawn, minimatch and tar ([#1791](https://github.com/mandakan/splitsmith/issues/1791)) ([6fa47c6](https://github.com/mandakan/splitsmith/commit/6fa47c6ea291899c9c7de04f514cfdb695194af7))
* **deps:** patch undici and fast-uri in the root and desktop lockfiles ([#1785](https://github.com/mandakan/splitsmith/issues/1785)) ([7aa4877](https://github.com/mandakan/splitsmith/commit/7aa4877c9b0e8ca9421c9deb64f77be2a2215b50))

## [0.89.0](https://github.com/mandakan/splitsmith/compare/v0.88.0...v0.89.0) (2026-10-27)


### Features

* **desktop:** build and smoke the Windows runtime in CI ([#1768](https://github.com/mandakan/splitsmith/issues/1768)) ([82e2b17](https://github.com/mandakan/splitsmith/commit/82e2b176ba5f0ce37ef71151a54885a8106d84be))
* **desktop:** our own static Windows ffmpeg ([#1770](https://github.com/mandakan/splitsmith/issues/1770)) ([41610ed](https://github.com/mandakan/splitsmith/commit/41610edd9c03566d9a8695f76b603191cfab2158))
* **desktop:** ship the Windows app ([#1773](https://github.com/mandakan/splitsmith/issues/1773)) ([65a2e5d](https://github.com/mandakan/splitsmith/commit/65a2e5deb4dd878076ab2481f4215b1211932b3a))
* **desktop:** teach the shell and the update feed about Windows ([#1766](https://github.com/mandakan/splitsmith/issues/1766)) ([e83a179](https://github.com/mandakan/splitsmith/commit/e83a17929544d25c579dc1f31de01c7750456be5))
* **desktop:** Windows launch check and release job ([#1772](https://github.com/mandakan/splitsmith/issues/1772)) ([c0cffeb](https://github.com/mandakan/splitsmith/commit/c0cffeb7203478bfdd19bc0b664c9f02d832ca72))
* **desktop:** Windows NSIS installer and portable zip ([#1771](https://github.com/mandakan/splitsmith/issues/1771)) ([15a3496](https://github.com/mandakan/splitsmith/commit/15a3496bacc0c83dc491ce7999f86822aeac683e))

## [0.88.0](https://github.com/mandakan/splitsmith/compare/v0.87.2...v0.88.0) (2026-10-27)


### Features

* **compare:** render a grid tile without an exported trim ([#1706](https://github.com/mandakan/splitsmith/issues/1706)) ([51a2d49](https://github.com/mandakan/splitsmith/commit/51a2d49bd8d38cb775bb558b61113c1e5b1882ac))
* **detection:** detect shots with no model download; CLAP becomes an opt-in model set ([#1750](https://github.com/mandakan/splitsmith/issues/1750)) ([bbeddab](https://github.com/mandakan/splitsmith/commit/bbeddaba1fc4b45b0e4cb97632abd7205cf0a309))
* **export:** progress panel with time left, and a hosted limit on exports at once ([#1725](https://github.com/mandakan/splitsmith/issues/1725)) ([bb08166](https://github.com/mandakan/splitsmith/commit/bb081664742dcc4b02bb41c8eba5cfd110b8584b))
* **grid:** render a hosted whole-match grid as one job per stage ([#1718](https://github.com/mandakan/splitsmith/issues/1718)) ([b335304](https://github.com/mandakan/splitsmith/commit/b33530477f842c46100ed21306ff25571535d868))
* **observability:** record the worker that ran each hosted job ([#1667](https://github.com/mandakan/splitsmith/issues/1667)) ([7268a9c](https://github.com/mandakan/splitsmith/commit/7268a9ce91215d467f4bc3e2671f0bbc1a26224e))
* reference footage in place on Windows through a pointer file ([#1749](https://github.com/mandakan/splitsmith/issues/1749)) ([3b855e0](https://github.com/mandakan/splitsmith/commit/3b855e01c9847bfe33e1b3f11a38c67a78f9be6a))
* **ui:** opt into the head camera audio model from Overview ([#1761](https://github.com/mandakan/splitsmith/issues/1761)) ([7a41ecf](https://github.com/mandakan/splitsmith/commit/7a41ecf7b4a494ee91d4988839f8ff3953f2d16c))


### Bug Fixes

* **agent:** a worker disabled in admin stops draining on the r2 wake channel ([#1701](https://github.com/mandakan/splitsmith/issues/1701)) ([#1708](https://github.com/mandakan/splitsmith/issues/1708)) ([879683f](https://github.com/mandakan/splitsmith/commit/879683f1ef6b067c343cb9c0acd1d0455c82aa61))
* **agent:** take SIGTERM through signal.signal where the loop has no handler ([#1748](https://github.com/mandakan/splitsmith/issues/1748)) ([15d9042](https://github.com/mandakan/splitsmith/commit/15d9042178807e1de92846a7411df3bb1bf28575))
* **beep:** save the beep before its trim, and keep a hosted trim that is still current ([#1694](https://github.com/mandakan/splitsmith/issues/1694)) ([334f957](https://github.com/mandakan/splitsmith/commit/334f957972e436463c254c6b9d101c7177b23a61))
* **compare:** name the missing trims and the in-app fix in the grid refusal ([#1695](https://github.com/mandakan/splitsmith/issues/1695)) ([c67ba52](https://github.com/mandakan/splitsmith/commit/c67ba52bc2a0b91a60338d1d753f827a80180c1a))
* **compare:** validate a hosted grid request from a listing, never pull trims ([#1689](https://github.com/mandakan/splitsmith/issues/1689)) ([fa83bd2](https://github.com/mandakan/splitsmith/commit/fa83bd2b767d0ffb2cd5277745cce0e82dd5e30f))
* **delete:** deleting a hosted match cancels only that match's jobs ([#1703](https://github.com/mandakan/splitsmith/issues/1703)) ([#1707](https://github.com/mandakan/splitsmith/issues/1707)) ([5863e8a](https://github.com/mandakan/splitsmith/commit/5863e8a4f4869b9996bd1e95ddad73a585deb0a8))
* **deploy:** give the worker job 16 GiB so a 4K dressed grid stage fits ([#1730](https://github.com/mandakan/splitsmith/issues/1730)) ([a750421](https://github.com/mandakan/splitsmith/commit/a750421480fa48e2180f8c137d8d3d10c9e6741f))
* **derived:** lock derived files without fcntl on Windows ([#1740](https://github.com/mandakan/splitsmith/issues/1740)) ([2cc3a1d](https://github.com/mandakan/splitsmith/commit/2cc3a1da402e8340436051df75891bacc4cf5628))
* **desktop:** check the DMG as users get it; make the bundled CLI's launcher relocatable ([#1717](https://github.com/mandakan/splitsmith/issues/1717)) ([e5221dd](https://github.com/mandakan/splitsmith/commit/e5221ddd6e32ab8d312288b075c0627f0b9b13f0))
* **export:** count a queued grid's stages in its first estimate ([#1726](https://github.com/mandakan/splitsmith/issues/1726)) ([aec9a54](https://github.com/mandakan/splitsmith/commit/aec9a543d760a7309320c34a6ba19bcf8d5f1a49))
* **export:** measure a part's rate from its first fraction ([#1729](https://github.com/mandakan/splitsmith/issues/1729)) ([25934af](https://github.com/mandakan/splitsmith/commit/25934af210ec2f0041170446d31405538eb542f4))
* **export:** queue a grid's jobs with their canvas, and count the upload ([#1727](https://github.com/mandakan/splitsmith/issues/1727)) ([0f46769](https://github.com/mandakan/splitsmith/commit/0f4676992eb061b9a9095769720b84cae7cf5876))
* **ffmpeg:** quote a filter value for both of ffmpeg's parsing passes ([#1751](https://github.com/mandakan/splitsmith/issues/1751)) ([1e76e21](https://github.com/mandakan/splitsmith/commit/1e76e2151813060c0eb1f0ad01cab41cc2b1cf2d))
* **footage-sort:** key a scanned clip by its posix path ([#1753](https://github.com/mandakan/splitsmith/issues/1753)) ([22517d3](https://github.com/mandakan/splitsmith/commit/22517d39fb12bd276012aec3122094dfc0a6595b))
* **footage-sort:** match the per-shooter run filter on posix clip ids ([#1756](https://github.com/mandakan/splitsmith/issues/1756)) ([a4b88cb](https://github.com/mandakan/splitsmith/commit/a4b88cbdf6684948c8b1c2fdcc62bc34d6f75a69))
* **footage:** a change of primary carries the audit to the new camera's clip ([#1666](https://github.com/mandakan/splitsmith/issues/1666)) ([f14e3f7](https://github.com/mandakan/splitsmith/commit/f14e3f74fcd775f628c12ea4db940572982c3677))
* **grid:** stop a cancelled grid export's running encode ([#1731](https://github.com/mandakan/splitsmith/issues/1731)) ([d9215fa](https://github.com/mandakan/splitsmith/commit/d9215faf0d8011eada23ba241720d0721ca771c0))
* **hosted:** bake the CLAP model into the images; workers fetch it at startup ([#1762](https://github.com/mandakan/splitsmith/issues/1762)) ([8dcaad9](https://github.com/mandakan/splitsmith/commit/8dcaad9071a9007aed810470e41128f8787c0525))
* **hosted:** keep no full-resolution trim in storage ([#1705](https://github.com/mandakan/splitsmith/issues/1705)) ([159758b](https://github.com/mandakan/splitsmith/commit/159758b9502720f1704ff311e12007b857d7dca6))
* **jobs:** report a hosted job's match_id on the wire ([#1687](https://github.com/mandakan/splitsmith/issues/1687)) ([dc20d04](https://github.com/mandakan/splitsmith/commit/dc20d040d4d8def863ef159bf8f1b6960a977a78))
* **jobs:** scope hosted find_active to the calling match ([#1702](https://github.com/mandakan/splitsmith/issues/1702)) ([73eb230](https://github.com/mandakan/splitsmith/commit/73eb230650682a867d327410e37294ffed4ad6b2))
* **jobs:** write a job's project fields through the port's read-modify-write ([#1690](https://github.com/mandakan/splitsmith/issues/1690)) ([1e9451a](https://github.com/mandakan/splitsmith/commit/1e9451a523fde91bf4efbae7c0f59346f09b3dbf))
* **lab:** a re-promote keeps the fixture's lab labels ([#1665](https://github.com/mandakan/splitsmith/issues/1665)) ([12fd0b1](https://github.com/mandakan/splitsmith/commit/12fd0b1d62c629dc191b5d9e9eb825b1dd03231f))
* name utf-8 on every text read, write and subprocess decode ([#1742](https://github.com/mandakan/splitsmith/issues/1742)) ([4c70bb9](https://github.com/mandakan/splitsmith/commit/4c70bb9017c771b2806ae992e743b65247f3b8b3))
* **observability:** take the worker's size from its deploy, not the sandbox ([#1669](https://github.com/mandakan/splitsmith/issues/1669)) ([bded337](https://github.com/mandakan/splitsmith/commit/bded3372f6b84554befc48fa10ed72babe783263))
* **queue:** run proxy jobs after every pipeline job ([#1693](https://github.com/mandakan/splitsmith/issues/1693)) ([fc9cfdf](https://github.com/mandakan/splitsmith/commit/fc9cfdf0596963e1e95cf3c9bfa2de431a6cd6b7))
* retry a Windows rename onto a file another handle briefly holds ([#1752](https://github.com/mandakan/splitsmith/issues/1752)) ([aecf1ea](https://github.com/mandakan/splitsmith/commit/aecf1ea185bffc6205ced2cb8697b2a4d758037c))
* **runtime:** on Windows find ffmpeg beside Python only by a runnable name ([#1755](https://github.com/mandakan/splitsmith/issues/1755)) ([0f34af4](https://github.com/mandakan/splitsmith/commit/0f34af47f31e7412045d84e151cef797e97a940f))
* **share:** a malformed query on a share GET is the uniform 404 ([#1663](https://github.com/mandakan/splitsmith/issues/1663)) ([cada2bd](https://github.com/mandakan/splitsmith/commit/cada2bd677fb5d503751ba281f454a591543d21e))
* **storage:** refuse Windows-absolute and backslash-traversing keys on every host ([#1747](https://github.com/mandakan/splitsmith/issues/1747)) ([912c704](https://github.com/mandakan/splitsmith/commit/912c704591e7dc70f4ca84ed131e6681300f13ff))
* store and key project paths with forward slashes on every platform ([#1741](https://github.com/mandakan/splitsmith/issues/1741)) ([fcb95eb](https://github.com/mandakan/splitsmith/commit/fcb95ebad597dd698270cbdcd5f158b76be5d4bf))
* **video-match:** ignore a Windows file's birth time, which is its copy time ([#1754](https://github.com/mandakan/splitsmith/issues/1754)) ([2efb4cc](https://github.com/mandakan/splitsmith/commit/2efb4cc28901bd25472bea3dde897b6eaabd9951))
* **worker:** count a live drain's job in the fan-out backlog ([#1711](https://github.com/mandakan/splitsmith/issues/1711)) ([58efda3](https://github.com/mandakan/splitsmith/commit/58efda3fb29b265f59e0c43dd4d49b5c4dc0af72))
* **worker:** end the one-shot drain before its timeout and recover killed workers' jobs ([#1697](https://github.com/mandakan/splitsmith/issues/1697)) ([17cc7ea](https://github.com/mandakan/splitsmith/commit/17cc7ea215a6d5129f29db70b53045bbd8efbc49))
* **worker:** escalate to the platform worker while submits keep coming ([#1668](https://github.com/mandakan/splitsmith/issues/1668)) ([c8c9f0e](https://github.com/mandakan/splitsmith/commit/c8c9f0e1970f03f216b425679a673125f3c2c1ed))
* **worker:** fan out for backlogs a live drain builds itself ([#1709](https://github.com/mandakan/splitsmith/issues/1709)) ([#1710](https://github.com/mandakan/splitsmith/issues/1710)) ([bb3d876](https://github.com/mandakan/splitsmith/commit/bb3d876321e2797e0513441f4e37bd4eadb07e43))
* **worker:** self-hosted boxes heartbeat through the bucket in r2 mode ([#1698](https://github.com/mandakan/splitsmith/issues/1698)) ([1b993c2](https://github.com/mandakan/splitsmith/commit/1b993c2f43a4297ab8979e593ee6f7c2b2642e98))
* **worker:** sweep the Cloud Run worker's source cache after every job ([#1679](https://github.com/mandakan/splitsmith/issues/1679)) ([fa4f3ed](https://github.com/mandakan/splitsmith/commit/fa4f3ede2234a1423f2d9867a29c2d8f43bd57d5))


### Performance

* **beep:** read a hosted beep detection's audio from a presigned URL ([#1716](https://github.com/mandakan/splitsmith/issues/1716)) ([db87483](https://github.com/mandakan/splitsmith/commit/db87483ddb93d1cb2e1c4fe1ab5cf3a23626a828))
* **export:** cut a hosted export's lossless trims from presigned URLs ([#1713](https://github.com/mandakan/splitsmith/issues/1713)) ([36294d5](https://github.com/mandakan/splitsmith/commit/36294d588a08c59c180952a8013531568cc3b63f))
* **grid:** probe a hosted grid's tiles in parallel while planning ([#1723](https://github.com/mandakan/splitsmith/issues/1723)) ([fdd854b](https://github.com/mandakan/splitsmith/commit/fdd854bc8cd5bd985c7ad31316261d1cd2d7e45f))
* **grid:** stitch a hosted grid from the segments its stage jobs published ([#1728](https://github.com/mandakan/splitsmith/issues/1728)) ([d5c5875](https://github.com/mandakan/splitsmith/commit/d5c5875a8be474d35c9237afe10ed71d8e1e21d7))
* **proxy:** stream the source to ffmpeg from a presigned URL ([#1696](https://github.com/mandakan/splitsmith/issues/1696)) ([35c859d](https://github.com/mandakan/splitsmith/commit/35c859ddbba38d9ea4644d45e1d601aca1ff0878))
* **trim:** cut a hosted trim from a presigned URL, not a download ([#1712](https://github.com/mandakan/splitsmith/issues/1712)) ([0a4eab3](https://github.com/mandakan/splitsmith/commit/0a4eab3745af3916c21326db7fe99232fcd1d052))
* **worker:** fan out beside a Cloud Run execution still booting ([#1720](https://github.com/mandakan/splitsmith/issues/1720)) ([13c48a2](https://github.com/mandakan/splitsmith/commit/13c48a2406e0d337f4fa4baf9d2f8e98f3b72b90))
* **worker:** give every queued grid stage a worker of its own ([#1719](https://github.com/mandakan/splitsmith/issues/1719)) ([193b901](https://github.com/mandakan/splitsmith/commit/193b901aff6576f7c810d49631d07c11b7ae2fb0))
* **worker:** keep no source cache between jobs on Cloud Run ([#1714](https://github.com/mandakan/splitsmith/issues/1714)) ([12312cb](https://github.com/mandakan/splitsmith/commit/12312cb01e8f233397d4881b2a5974b156b9dc2a))
* **worker:** wake once for a grid's whole batch of stage jobs ([#1724](https://github.com/mandakan/splitsmith/issues/1724)) ([3cafd58](https://github.com/mandakan/splitsmith/commit/3cafd5830feccc96a0da6469dfdc997389596850))


### Documentation

* **saas:** replace the hosted cost estimate with the measured one ([#1738](https://github.com/mandakan/splitsmith/issues/1738)) ([4028288](https://github.com/mandakan/splitsmith/commit/4028288d062abd330167e97b317bf8aa6cb78330))


### Build / CI

* add a non-blocking Windows probe that reports what breaks ([#1739](https://github.com/mandakan/splitsmith/issues/1739)) ([ca99107](https://github.com/mandakan/splitsmith/commit/ca9910741f073bfc52ea0d50e4a7282688d4dc7e))
* cache apt's downloads so a crawling Ubuntu mirror stops stalling shards ([#1660](https://github.com/mandakan/splitsmith/issues/1660)) ([2dccc1f](https://github.com/mandakan/splitsmith/commit/2dccc1f8f7e1f1cce558dd3aa5f02234036ded72))
* check text out with LF on every platform ([#1758](https://github.com/mandakan/splitsmith/issues/1758)) ([266cf50](https://github.com/mandakan/splitsmith/commit/266cf5072b35c75814d30826b3e2b1d481de1a29))
* **desktop:** bump electron to 44.9.3 ([#1664](https://github.com/mandakan/splitsmith/issues/1664)) ([125239d](https://github.com/mandakan/splitsmith/commit/125239d6606b216fc1125f8481b03b664ff84d0e))

## [0.87.2](https://github.com/mandakan/splitsmith/compare/v0.87.1...v0.87.2) (2026-10-22)


### Performance

* **hosted:** ping pooled connections in one round trip, and log tracebacks ([#1658](https://github.com/mandakan/splitsmith/issues/1658)) ([9db52e3](https://github.com/mandakan/splitsmith/commit/9db52e3469e535afd4292da761d667380673119f))

## [0.87.1](https://github.com/mandakan/splitsmith/compare/v0.87.0...v0.87.1) (2026-10-22)


### Bug Fixes

* **hosted:** keep uploads under Cloud Run's 32 MiB and remove what was left of Railway ([#1655](https://github.com/mandakan/splitsmith/issues/1655)) ([836f422](https://github.com/mandakan/splitsmith/commit/836f422ebbe9c52d742c2a5799e928dce8ffa8f9))

## [0.87.0](https://github.com/mandakan/splitsmith/compare/v0.86.0...v0.87.0) (2026-10-22)


### Features

* **hosted:** deploy to Google Cloud Run, with the worker as a job and bucket wakes ([#1654](https://github.com/mandakan/splitsmith/issues/1654)) ([d170ba7](https://github.com/mandakan/splitsmith/commit/d170ba7ec174c46570b45d6d0e409a6ea7f1b322))
* **looks:** a sting can draw with the frames either side of the cut ([#1535](https://github.com/mandakan/splitsmith/issues/1535)) ([#1645](https://github.com/mandakan/splitsmith/issues/1645)) ([9e9629c](https://github.com/mandakan/splitsmith/commit/9e9629c58b3861a2e0f423785ecd42456d2b37f5))
* stage details, typed stage data and shooting order for the sort ([#1652](https://github.com/mandakan/splitsmith/issues/1652)) ([20eae47](https://github.com/mandakan/splitsmith/commit/20eae474643b54ea8cbaf56851c1765684767edf))
* **ui:** compare a clip with a sorted shooter on Sort footage ([#1644](https://github.com/mandakan/splitsmith/issues/1644)) ([7f8ee9a](https://github.com/mandakan/splitsmith/commit/7f8ee9a45852ef6d81f6c423ba82efc3b45c254c))


### Bug Fixes

* **compare:** a grid with no summary hold holds each tile's last frame ([#1647](https://github.com/mandakan/splitsmith/issues/1647)) ([#1650](https://github.com/mandakan/splitsmith/issues/1650)) ([0df45a9](https://github.com/mandakan/splitsmith/commit/0df45a915cf9ca66ae0be97c88189e12deb8ed6b))
* **hosted:** run the runtime as least-privilege roles so RLS applies on Neon ([#1651](https://github.com/mandakan/splitsmith/issues/1651)) ([b1ae690](https://github.com/mandakan/splitsmith/commit/b1ae690d82b6fdd3988c8c345835bc94f530cf0b))
* **looks:** flag and refresh old copies of Broadcast templates ([#1648](https://github.com/mandakan/splitsmith/issues/1648)) ([#1649](https://github.com/mandakan/splitsmith/issues/1649)) ([afe298f](https://github.com/mandakan/splitsmith/commit/afe298fef501057f56c890d1834dcafbffd9876b))


### Build / CI

* **deps-dev:** bump vite from 6.4.3 to 6.4.4 in /src/splitsmith/ui_static ([#1639](https://github.com/mandakan/splitsmith/issues/1639)) ([4fb47e7](https://github.com/mandakan/splitsmith/commit/4fb47e749113f6dc36d75591a6ba786776b1008f))
* **deps-dev:** bump vitest to 4.1.12 and the desktop's vite to 8.3.5 ([#1653](https://github.com/mandakan/splitsmith/issues/1653)) ([54e458d](https://github.com/mandakan/splitsmith/commit/54e458d9a557d016933e164cede1d142a8992215))
* **deps:** bump pillow from 12.3.0 to 13.0.0 ([#1638](https://github.com/mandakan/splitsmith/issues/1638)) ([a89f8d2](https://github.com/mandakan/splitsmith/commit/a89f8d2c7ed7386ea1efca778ea175ee946260d3))

## [0.86.0](https://github.com/mandakan/splitsmith/compare/v0.85.1...v0.86.0) (2026-10-21)


### Features

* **desktop:** macOS app and DMG icon ([#1642](https://github.com/mandakan/splitsmith/issues/1642)) ([24941bc](https://github.com/mandakan/splitsmith/commit/24941bc94dcab342fd5b19d217548f5080d70e7d))
* **lab:** recognise Google Pixel phones, promote Black Handgun 2023 to the corpus ([#1641](https://github.com/mandakan/splitsmith/issues/1641)) ([9722871](https://github.com/mandakan/splitsmith/commit/972287186d7e403ae1a42c439766f0bb573fca3c))
* **ui:** Re-cut trim under Advanced, and keep joined clips' audio in step ([#1640](https://github.com/mandakan/splitsmith/issues/1640)) ([1cf5332](https://github.com/mandakan/splitsmith/commit/1cf53320b54e6ae307cd399691cee35914cb32f7))

## [0.85.1](https://github.com/mandakan/splitsmith/compare/v0.85.0...v0.85.1) (2026-10-21)


### Bug Fixes

* **deps:** bump certifi to 2026.10.19 for the emSign CA removal ([#1637](https://github.com/mandakan/splitsmith/issues/1637)) ([f4ea3ea](https://github.com/mandakan/splitsmith/commit/f4ea3ea478d4f2a0e5a874ae101a2a917d3b41f6))


### Documentation

* sharper README tagline, add PyPI classifiers for the python badge ([#1635](https://github.com/mandakan/splitsmith/issues/1635)) ([d2e23ba](https://github.com/mandakan/splitsmith/commit/d2e23bade080d2d7f6549328a61b7a45d6c4b17b))

## [0.85.0](https://github.com/mandakan/splitsmith/compare/v0.84.0...v0.85.0) (2026-10-20)


### Features

* **audit:** loop the beep audition on the beep step, with the L key ([#1630](https://github.com/mandakan/splitsmith/issues/1630)) ([2ab6a3b](https://github.com/mandakan/splitsmith/commit/2ab6a3b14a358ce241ad555f56a3e3d89cf5318f))


### Bug Fixes

* **desktop:** exports never silently drop overlays and cards for want of the renderer ([#1632](https://github.com/mandakan/splitsmith/issues/1632)) ([422c082](https://github.com/mandakan/splitsmith/commit/422c0827899ca746a117baa5a23874d805f9f6b4))

## [0.84.0](https://github.com/mandakan/splitsmith/compare/v0.83.0...v0.84.0) (2026-10-20)


### Features

* **audit:** Play from beep on the beep step, with the B key ([#1623](https://github.com/mandakan/splitsmith/issues/1623)) ([d9d1a9d](https://github.com/mandakan/splitsmith/commit/d9d1a9d2599dcb0053d89404ea72e6486e895d0c))


### Bug Fixes

* **audit:** every audit is on the clock of the clip Audit plays ([#1626](https://github.com/mandakan/splitsmith/issues/1626)) ([0e72318](https://github.com/mandakan/splitsmith/commit/0e723185371849f81057a9bc89706a76b194cb7c))
* **footage:** a camera without a confirmed beep never becomes an audited stage's primary by a move ([#1627](https://github.com/mandakan/splitsmith/issues/1627)) ([71bd749](https://github.com/mandakan/splitsmith/commit/71bd749c051f5ecca545e2eae281889991cbfe73))
* **hosted:** the worker channel's goodbye stamp no longer leaks a pooled connection ([#1625](https://github.com/mandakan/splitsmith/issues/1625)) ([21b6f32](https://github.com/mandakan/splitsmith/commit/21b6f32023eebb91d582dca475abb8afb642e92f))
* **ui:** side panels fit a phone's screen, and page headers wrap instead of widening the page ([#1628](https://github.com/mandakan/splitsmith/issues/1628)) ([1dbb4be](https://github.com/mandakan/splitsmith/commit/1dbb4be1c40fb0b349fa985bf5c95ccb4384672d))


### Documentation

* how to place a shot by eye, with annotated real waveforms ([#1387](https://github.com/mandakan/splitsmith/issues/1387)) ([3993fbb](https://github.com/mandakan/splitsmith/commit/3993fbbc4e980dc5a13eef093901cbba6f00de61))
* README and LAB.md agree on a 3-voter ensemble, an optional Voter E and the rise foot ([#1629](https://github.com/mandakan/splitsmith/issues/1629)) ([ed67937](https://github.com/mandakan/splitsmith/commit/ed6793711d78bdc5e269d1c19d0fad84e1514b31))

## [0.83.0](https://github.com/mandakan/splitsmith/compare/v0.82.1...v0.83.0) (2026-10-20)


### Features

* **identity:** logos can be SVG, checked as an image and nothing else ([#1620](https://github.com/mandakan/splitsmith/issues/1620)) ([5d94727](https://github.com/mandakan/splitsmith/commit/5d947272d6eca8e62ff7c23cae81b6323a984f70))

## [0.82.1](https://github.com/mandakan/splitsmith/compare/v0.82.0...v0.82.1) (2026-10-20)


### Bug Fixes

* **api:** the health response's version is a factory, so a release bump no longer stales the OpenAPI export ([#1618](https://github.com/mandakan/splitsmith/issues/1618)) ([ddc4cd0](https://github.com/mandakan/splitsmith/commit/ddc4cd0975dfc45319cc880ed099f112dd4138c8))
* **desktop:** every export runs the bundled ffmpeg, never whatever PATH holds ([#1621](https://github.com/mandakan/splitsmith/issues/1621)) ([0f5e7c0](https://github.com/mandakan/splitsmith/commit/0f5e7c0ad5ca37402750e15a60bc5612a9abf68d))

## [0.82.0](https://github.com/mandakan/splitsmith/compare/v0.81.0...v0.82.0) (2026-10-20)


### Features

* **api:** the project payload has a view model, and the SPA's project types come from it ([#1607](https://github.com/mandakan/splitsmith/issues/1607)) ([271079a](https://github.com/mandakan/splitsmith/commit/271079ab4a18567b938bc7c755ac1424ff0dfba0))
* **api:** type the origin, capability, worker, link and author fields ([#1601](https://github.com/mandakan/splitsmith/issues/1601)) ([cec4116](https://github.com/mandakan/splitsmith/commit/cec41163932e6cf6c135d5b623c3d0b01e365f00))
* **breakdown:** review proposals from the keyboard ([#1576](https://github.com/mandakan/splitsmith/issues/1576)) ([e726a4e](https://github.com/mandakan/splitsmith/commit/e726a4e4a2363728eb4c52e0d89148e99f1b045f))
* **highlights:** the reel shows the shooter's main camera ([#1574](https://github.com/mandakan/splitsmith/issues/1574)) ([631bfae](https://github.com/mandakan/splitsmith/commit/631bfaee29874d5028de702359a83bd9ce0d913a))
* **spa:** generate the wire types from the server's OpenAPI document ([#1595](https://github.com/mandakan/splitsmith/issues/1595)) ([7c7af98](https://github.com/mandakan/splitsmith/commit/7c7af98df2005807dfcaff8d336ef60e2376ba9a))
* **spa:** response schemas say every field is present ([#1600](https://github.com/mandakan/splitsmith/issues/1600)) ([89b763c](https://github.com/mandakan/splitsmith/commit/89b763c7f5ae203acbc6cc37540c8913de295ca7))
* **spa:** twenty more wire types come from the server ([#1606](https://github.com/mandakan/splitsmith/issues/1606)) ([68c35bc](https://github.com/mandakan/splitsmith/commit/68c35bcf852415bfb3d96eea9e385382c3021e8b))
* **ui:** the storage port, both implementations and the contract suite ([#1602](https://github.com/mandakan/splitsmith/issues/1602)) ([2dd51df](https://github.com/mandakan/splitsmith/commit/2dd51df0fb3fb5e2e9a96f6d0153b284323aac01))


### Bug Fixes

* **export:** the history row says which requested format a stage run did not write ([#1617](https://github.com/mandakan/splitsmith/issues/1617)) ([6d86455](https://github.com/mandakan/splitsmith/commit/6d864550d044bc1c240a28d189d4c078bc39d979))
* **hosted:** a job run outside a request knows whether its match is a desktop mirror ([#1615](https://github.com/mandakan/splitsmith/issues/1615)) ([931925f](https://github.com/mandakan/splitsmith/commit/931925f26c26b0b34fbb8546fd2b4e0c2c5d3974))
* **picker:** stages audited counts the stages every filmed shooter finished ([#1616](https://github.com/mandakan/splitsmith/issues/1616)) ([2fdacf7](https://github.com/mandakan/splitsmith/commit/2fdacf735e50334d5e0d55304551127675c1ac15))
* **youtube:** end the description with Made with splitsmith ([#1577](https://github.com/mandakan/splitsmith/issues/1577)) ([0de6765](https://github.com/mandakan/splitsmith/commit/0de676580137a3f3c322277c96bb7812aebfa494))


### Refactors

* package the beep family as splitsmith.beep ([#1594](https://github.com/mandakan/splitsmith/issues/1594)) ([192e212](https://github.com/mandakan/splitsmith/commit/192e2120fd897e5b2f1eedbd383e912348405302))
* package the look family as splitsmith.look ([#1592](https://github.com/mandakan/splitsmith/issues/1592)) ([51ae6c3](https://github.com/mandakan/splitsmith/commit/51ae6c341360c3cfe40ec5ba8025f8e3371913b3))
* package the overlay family as splitsmith.overlay ([#1590](https://github.com/mandakan/splitsmith/issues/1590)) ([acd6193](https://github.com/mandakan/splitsmith/commit/acd6193ebf88d6ca60f683ce4ea5266e611a9d95))
* package the reel family as splitsmith.reel ([#1593](https://github.com/mandakan/splitsmith/issues/1593)) ([fdc8717](https://github.com/mandakan/splitsmith/commit/fdc87170edb34d5fa77855a32780c36bd5991584))
* **spa:** split lib/api.ts by domain and drop its unused functions ([#1589](https://github.com/mandakan/splitsmith/issues/1589)) ([4c88d30](https://github.com/mandakan/splitsmith/commit/4c88d30d813e83030750d2a367e2a0eb59dfdc78))
* **tests:** split test_ui_server.py along the router seams ([#1588](https://github.com/mandakan/splitsmith/issues/1588)) ([ecb20cf](https://github.com/mandakan/splitsmith/commit/ecb20cfe8696f5db08d5a242ff8a8b1c32e65cde))
* **ui:** AppState's document accessors go through the storage port ([#1603](https://github.com/mandakan/splitsmith/issues/1603)) ([dc3056f](https://github.com/mandakan/splitsmith/commit/dc3056ff62cc239ffa5d11a0fab1cc63fac56fa4))
* **ui:** audit docs are loaded on both sides, and the project model never reads one ([#1609](https://github.com/mandakan/splitsmith/issues/1609)) ([edd9eba](https://github.com/mandakan/splitsmith/commit/edd9eba95be0d5aa0896226683210fead1750fcd))
* **ui:** bind_state takes the storage port, and the models never see the database store ([#1610](https://github.com/mandakan/splitsmith/issues/1610)) ([45ad9a6](https://github.com/mandakan/splitsmith/commit/45ad9a6c6de8f6ba4b23b89312946cbfbdf9f5fe))
* **ui:** lift create_app's helper closures to module level ([#1583](https://github.com/mandakan/splitsmith/issues/1583)) ([1aec8c6](https://github.com/mandakan/splitsmith/commit/1aec8c6d5998ffbc0cd6b6c6c680e297736fe28f))
* **ui:** move request context and AppState out of server.py ([#1582](https://github.com/mandakan/splitsmith/issues/1582)) ([762f31c](https://github.com/mandakan/splitsmith/commit/762f31c6c1a386587b0052a959da27ecdd070686))
* **ui:** move the account-level routes into ui/me_api.py ([#1587](https://github.com/mandakan/splitsmith/issues/1587)) ([edcd8b9](https://github.com/mandakan/splitsmith/commit/edcd8b9f6c18a7b2451aa1e4098dfb41fa06d0b8))
* **ui:** move the match-level routes into ui/match_api.py ([#1586](https://github.com/mandakan/splitsmith/issues/1586)) ([0d62faf](https://github.com/mandakan/splitsmith/commit/0d62faf3ba557105e8fc69aa299bae598fb7260c))
* **ui:** move the per-stage routes into ui/stages_api.py ([#1584](https://github.com/mandakan/splitsmith/issues/1584)) ([407b2e3](https://github.com/mandakan/splitsmith/commit/407b2e34d6a22945cc8a0a781374c4e326f99bf9))
* **ui:** move the remaining per-shooter routes into ui/shooters_api.py ([#1585](https://github.com/mandakan/splitsmith/issues/1585)) ([9c596e7](https://github.com/mandakan/splitsmith/commit/9c596e705fb10332ae33f706e9e94e9e37d932ae))
* **ui:** no route asks whether a state store is bound, and tests never prefetch models ([#1611](https://github.com/mandakan/splitsmith/issues/1611)) ([841f87a](https://github.com/mandakan/splitsmith/commit/841f87a21f4f5a5dfbb2fd1f44c7088e29e0f3ff))
* **ui:** the audit and export-run writers go through the port ([#1604](https://github.com/mandakan/splitsmith/issues/1604)) ([d537c56](https://github.com/mandakan/splitsmith/commit/d537c568570d54b45ef052a45f1e5395c155e655))
* **ui:** the handlers' audit read-modify-writes are update_audit_at merges ([#1608](https://github.com/mandakan/splitsmith/issues/1608)) ([5e07902](https://github.com/mandakan/splitsmith/commit/5e079021069dd5e8391bdd2448796bba6cb05429))


### Documentation

* the storage port design ([#1581](https://github.com/mandakan/splitsmith/issues/1581)) ([#1599](https://github.com/mandakan/splitsmith/issues/1599)) ([d24940b](https://github.com/mandakan/splitsmith/commit/d24940b57d3ddceed7f7db77de4011dea356f133))


### Build / CI

* **deps:** bump mcp from 1.28.1 to 1.30.0 ([#1510](https://github.com/mandakan/splitsmith/issues/1510)) ([b5912a8](https://github.com/mandakan/splitsmith/commit/b5912a815cc0f174dff2be3a2ff58666d18e00b6))
* **deps:** resolve the open npm Dependabot alerts ([#1578](https://github.com/mandakan/splitsmith/issues/1578)) ([1a778af](https://github.com/mandakan/splitsmith/commit/1a778afb883922bda901710579e84626726de42f))

## [0.81.0](https://github.com/mandakan/splitsmith/compare/v0.80.0...v0.81.0) (2026-10-18)


### Features

* **export:** a Grade row on the Export page, with your own LUTs ([#1568](https://github.com/mandakan/splitsmith/issues/1568)) ([2448130](https://github.com/mandakan/splitsmith/commit/24481300d49d110c0f3c7f11faaacdc5e60cc29d))
* **highlights:** colour-grade the reel's footage ([#1569](https://github.com/mandakan/splitsmith/issues/1569)) ([b6b914f](https://github.com/mandakan/splitsmith/commit/b6b914f04ccbe73edbb29b9dc040cb3176a4c84e))
* **looks:** a colour grade for the Broadcast Look ([#1571](https://github.com/mandakan/splitsmith/issues/1571)) ([2728add](https://github.com/mandakan/splitsmith/commit/2728add9faa2a4b1c08141ba7776a7f25deb2c03))
* **looks:** the Broadcast Look has sound ([#1570](https://github.com/mandakan/splitsmith/issues/1570)) ([97e2bdd](https://github.com/mandakan/splitsmith/commit/97e2bdd8ce8517735b2e04f0bbe1ac8fd2416593))
* **render:** colour grades from 3D LUTs, with presets and a Look's own ([#1566](https://github.com/mandakan/splitsmith/issues/1566)) ([04388cc](https://github.com/mandakan/splitsmith/commit/04388cc85b1bb464ab0f694aae7c3f6d716325db))

## [0.80.0](https://github.com/mandakan/splitsmith/compare/v0.79.0...v0.80.0) (2026-10-18)


### Features

* **export:** the app's MP4 export mixes in the Look's sounds ([#1565](https://github.com/mandakan/splitsmith/issues/1565)) ([4bb90d7](https://github.com/mandakan/splitsmith/commit/4bb90d79688c4e83091dba9d21701d90f1d4746b))
* **looks:** a template declares its own sounds ([#1563](https://github.com/mandakan/splitsmith/issues/1563)) ([3cb3d9b](https://github.com/mandakan/splitsmith/commit/3cb3d9b8e49fa0681500ff5fda1b7c085ccc23c2))
* **looks:** dress an export in a Look's sounds, and carry its credits ([#1561](https://github.com/mandakan/splitsmith/issues/1561)) ([20c6dc5](https://github.com/mandakan/splitsmith/commit/20c6dc51f3ef989f142038e178b62e01f3879f0f))


### Bug Fixes

* **cli:** draw a stale overlay again instead of leaving the stage without its HUD ([#1564](https://github.com/mandakan/splitsmith/issues/1564)) ([10e9009](https://github.com/mandakan/splitsmith/commit/10e90093fb07975c85427c6351fa6377f7d07ecc))

## [0.79.0](https://github.com/mandakan/splitsmith/compare/v0.78.0...v0.79.0) (2026-10-18)


### Features

* **beep:** find secondary cameras' beeps from the primary's ([#1442](https://github.com/mandakan/splitsmith/issues/1442)) ([#1546](https://github.com/mandakan/splitsmith/issues/1546)) ([0512ea4](https://github.com/mandakan/splitsmith/commit/0512ea4c8f0894a10e94fbb533cbe387975c430d))
* **breakdown:** add a region anywhere on a phone, over another one too ([#1540](https://github.com/mandakan/splitsmith/issues/1540)) ([90a275a](https://github.com/mandakan/splitsmith/commit/90a275af83e3d94f132446947c6ff5c2b27a4f78))
* **breakdown:** pick the shooter and stage on a phone; nothing opens by itself ([#1538](https://github.com/mandakan/splitsmith/issues/1538)) ([ede18d5](https://github.com/mandakan/splitsmith/commit/ede18d51a927aa8acad665e4f99d24826fc778fe))
* **breakdown:** switch camera on the phone ([#1541](https://github.com/mandakan/splitsmith/issues/1541)) ([aea3e27](https://github.com/mandakan/splitsmith/commit/aea3e2720567473eb05ecb6efa65729aa678952a))
* **coach:** one Draw, the timer's; standard starts; budget from regions ([#1545](https://github.com/mandakan/splitsmith/issues/1545)) ([b7d9bf7](https://github.com/mandakan/splitsmith/commit/b7d9bf7f72884ff9c48b596da02c62085d9a20e1))
* **highlights:** an automated highlight reel of your match ([#1560](https://github.com/mandakan/splitsmith/issues/1560)) ([50c3e26](https://github.com/mandakan/splitsmith/commit/50c3e268a2b019d9239d9aa7a8c7bcdffee2eb75))
* **site:** New in splitsmith, a Looks gallery and the videos ([#1549](https://github.com/mandakan/splitsmith/issues/1549)) ([2fd9dc0](https://github.com/mandakan/splitsmith/commit/2fd9dc08c14c0756e4eed2ac974791f316943ca6))
* **sync:** Breakdown regions sync both ways ([#1543](https://github.com/mandakan/splitsmith/issues/1543)) ([88fa1c3](https://github.com/mandakan/splitsmith/commit/88fa1c3eacb5db821d5c8305622193dd6ed802a6))
* **whats-new:** link a video from an entry ([#1548](https://github.com/mandakan/splitsmith/issues/1548)) ([f18a7b6](https://github.com/mandakan/splitsmith/commit/f18a7b62e5f8d84c8ce4e65627fc429d657a4568))


### Bug Fixes

* **jobs:** a worker that does not know a job kind fails the job instead of stranding it ([#1544](https://github.com/mandakan/splitsmith/issues/1544)) ([b8b167f](https://github.com/mandakan/splitsmith/commit/b8b167f27d1d05689b0498d7513f8ee0d7585349))
* **overlay:** redraw a template overlay when the data it draws changes ([#1542](https://github.com/mandakan/splitsmith/issues/1542)) ([4df9e2a](https://github.com/mandakan/splitsmith/commit/4df9e2af1fcc35dfd6a482e344beac1ed37238eb))


### Documentation

* **claude:** ASCII-only CLAUDE.md, enforced by the guard ([#1555](https://github.com/mandakan/splitsmith/issues/1555)) ([1d2734d](https://github.com/mandakan/splitsmith/commit/1d2734de01ee29b43922ebc9aeb32111a640929d))
* **claude:** move desktop app section into a path-scoped rule ([#1557](https://github.com/mandakan/splitsmith/issues/1557)) ([d30b487](https://github.com/mandakan/splitsmith/commit/d30b487719ae2b9dac12362e514c7a630a0615cb))
* **claude:** move detection into rules; guard CLAUDE.md size and rule globs ([#1554](https://github.com/mandakan/splitsmith/issues/1554)) ([be9b357](https://github.com/mandakan/splitsmith/commit/be9b3575c88634bf6d41e1264a5265c08a8ee46a))
* **claude:** move export presets section into a path-scoped rule ([#1556](https://github.com/mandakan/splitsmith/issues/1556)) ([7fc5f4c](https://github.com/mandakan/splitsmith/commit/7fc5f4cad33724783e593db06ffa59a36ce433bb))
* **claude:** move hosted, sync and derived media sections into path-scoped rules ([#1553](https://github.com/mandakan/splitsmith/issues/1553)) ([0813f14](https://github.com/mandakan/splitsmith/commit/0813f141bd158c92e66883f564f617af288d2c1a))
* **claude:** move rendered cards section into path-scoped rules ([#1550](https://github.com/mandakan/splitsmith/issues/1550)) ([26cbaa4](https://github.com/mandakan/splitsmith/commit/26cbaa49b352e09cbf8e46eafb31b60902875c30))
* **claude:** move share-link section into a path-scoped rule ([#1558](https://github.com/mandakan/splitsmith/issues/1558)) ([e010206](https://github.com/mandakan/splitsmith/commit/e0102069ed898157c4dade3e1b3c3ef22cc01abf))
* **claude:** move stage events section into path-scoped rules ([#1551](https://github.com/mandakan/splitsmith/issues/1551)) ([6ce8ab2](https://github.com/mandakan/splitsmith/commit/6ce8ab2c02111d2da9e414f62d58dd192f7ce6d9))
* **claude:** move UI visual budget section into path-scoped rules ([#1552](https://github.com/mandakan/splitsmith/issues/1552)) ([bab8175](https://github.com/mandakan/splitsmith/commit/bab81753aeab4743b6a30b580751b70cfbb2eda5))

## [0.78.0](https://github.com/mandakan/splitsmith/compare/v0.77.0...v0.78.0) (2026-10-17)


### Features

* **beep:** put the detected beep on the timer tone's start; audit the corpus beep labels ([#1532](https://github.com/mandakan/splitsmith/issues/1532)) ([487bb62](https://github.com/mandakan/splitsmith/commit/487bb6274eb95320fb39370b558cdd6d7f4e67dd))
* **looks:** a Broadcast Look that fills every slot and shows every region ([#1537](https://github.com/mandakan/splitsmith/issues/1537)) ([dc7cf99](https://github.com/mandakan/splitsmith/commit/dc7cf99f80b237b6e99040d72efef579c051a3ae))


### Bug Fixes

* **events:** a region before a moved beep starts at the beep; one bad region no longer hides the rest ([#1534](https://github.com/mandakan/splitsmith/issues/1534)) ([6a09a55](https://github.com/mandakan/splitsmith/commit/6a09a5575e485ecb545bde5d825d576b74ad4d86))
* **hud:** a reload refills to the magazine's capacity, never one over ([#1536](https://github.com/mandakan/splitsmith/issues/1536)) ([753e98d](https://github.com/mandakan/splitsmith/commit/753e98dbd5da6e78a2ab08b618b039d8f90b3456))

## [0.77.0](https://github.com/mandakan/splitsmith/compare/v0.76.0...v0.77.0) (2026-10-17)


### Features

* **beep:** a spectrogram and the timer's own band on the beep step, and a tone check ([#1531](https://github.com/mandakan/splitsmith/issues/1531)) ([7acd72c](https://github.com/mandakan/splitsmith/commit/7acd72c50725eb95d09fd17e5d00df3f193bfd7e))
* **breakdown:** draw regions ([#1523](https://github.com/mandakan/splitsmith/issues/1523)) ([68ea31f](https://github.com/mandakan/splitsmith/commit/68ea31f283b69922532caef3c5f483ce0693fe99))
* **breakdown:** review proposals on a phone ([#1521](https://github.com/mandakan/splitsmith/issues/1521)) ([db04d34](https://github.com/mandakan/splitsmith/commit/db04d34ac60bc7af0986e3acfddc6418a82d88fa))
* **breakdown:** the Draw figure is the draw region ([#1524](https://github.com/mandakan/splitsmith/issues/1524)) ([60e4b0d](https://github.com/mandakan/splitsmith/commit/60e4b0d21dcd9be03052f053b59fe2c0587f702f))
* **export:** a Use Breakdown switch on every export ([#1526](https://github.com/mandakan/splitsmith/issues/1526)) ([15249bf](https://github.com/mandakan/splitsmith/commit/15249bf2c07ed97024e6203ac328e298cc7de612))
* HUD data providers, movement proposals and Keep all ([#1518](https://github.com/mandakan/splitsmith/issues/1518)) ([7ced484](https://github.com/mandakan/splitsmith/commit/7ced4847405c33e9df7f1819f2ed7ce7bea60e79))
* **looks:** stage and match summary templates ([#1519](https://github.com/mandakan/splitsmith/issues/1519)) ([acffef7](https://github.com/mandakan/splitsmith/commit/acffef76e579c0f3260fb66757c458e201a0d810))
* **overlay:** the draw band, and shot 1 shows the draw ([#1525](https://github.com/mandakan/splitsmith/issues/1525)) ([4ce5cf9](https://github.com/mandakan/splitsmith/commit/4ce5cf96dddcd773a5c9ab6c82c1590c55b56141))


### Bug Fixes

* **breakdown:** frame steps use the clip's own frame rate ([#1520](https://github.com/mandakan/splitsmith/issues/1520)) ([270ba38](https://github.com/mandakan/splitsmith/commit/270ba38b637b24ad0ec9f1898a3c178e90ac5975))
* **breakdown:** the band runs past the last shot; Breakdown before Coach; one draw hue ([#1527](https://github.com/mandakan/splitsmith/issues/1527)) ([55b3ff6](https://github.com/mandakan/splitsmith/commit/55b3ff65348cbcf8235f2e267670a36ee8ec8b50))
* **coach:** one hue map, and a pattern per class so colour is never the only cue ([#1529](https://github.com/mandakan/splitsmith/issues/1529)) ([506228e](https://github.com/mandakan/splitsmith/commit/506228e73e4ff12d36af325da785c6ba26a703f1))
* **overview:** count beep, shots and audit over the shooters with footage ([#1516](https://github.com/mandakan/splitsmith/issues/1516)) ([0d4e9df](https://github.com/mandakan/splitsmith/commit/0d4e9df1686fe184432eeed574867345928267f3))

## [0.76.0](https://github.com/mandakan/splitsmith/compare/v0.75.0...v0.76.0) (2026-10-16)


### Features

* **audit:** the desktop beep step scales its waveform to what is on screen ([f352720](https://github.com/mandakan/splitsmith/commit/f3527207f043343c88a7588c74a112bbcda0e85a))
* **detection:** choose a stage's shots together with a whole-stage decoder, on by default ([9bde3f0](https://github.com/mandakan/splitsmith/commit/9bde3f0d004b5a33f047b4fe85f1731c1e3f638e))
* **footage:** link a shooter added by name to the scoreboard ([a41aa82](https://github.com/mandakan/splitsmith/commit/a41aa82e6cad8e609b2bcfe97cb3809edba15e05))


### Bug Fixes

* **audit:** reload the stage when its detection ends between two polls ([ad4caf1](https://github.com/mandakan/splitsmith/commit/ad4caf15e63a8b8b9d515d090b613086b45a4851))
* **footage-sort:** naming a clip never undoes the clip named before it ([86012b2](https://github.com/mandakan/splitsmith/commit/86012b2b6168550b641ed0587a5f53b1ebf6bd2b))
* **footage:** making a clip primary swaps safely, keeping a confirmed beep and a backup ([e83295e](https://github.com/mandakan/splitsmith/commit/e83295ec8aa3bdee066371932cd9d71017a9a577))

## [0.75.0](https://github.com/mandakan/splitsmith/compare/v0.74.0...v0.75.0) (2026-10-15)


### Features

* **beep:** a secondary's beep may start before its clip; Höstfinalen re-snapped ([#1491](https://github.com/mandakan/splitsmith/issues/1491)) ([cbf4fef](https://github.com/mandakan/splitsmith/commit/cbf4feff8a771a5552765bbfcbcf762a977e7fdf))

## [0.74.0](https://github.com/mandakan/splitsmith/compare/v0.73.1...v0.74.0) (2026-10-15)


### Features

* **beep:** the phone's beep picker fits a quiet beep and snaps to its start ([#1489](https://github.com/mandakan/splitsmith/issues/1489)) ([fcaea4f](https://github.com/mandakan/splitsmith/commit/fcaea4f86c34fcc431f31e62950b4ada9cb60e5b))

## [0.73.1](https://github.com/mandakan/splitsmith/compare/v0.73.0...v0.73.1) (2026-10-15)


### Bug Fixes

* **sync:** a confirmed secondary keeps its beep snippet for the recheck ([#1487](https://github.com/mandakan/splitsmith/issues/1487)) ([87b1122](https://github.com/mandakan/splitsmith/commit/87b11227281f172ce8853d7d67988ed78984e062))

## [0.73.0](https://github.com/mandakan/splitsmith/compare/v0.72.0...v0.73.0) (2026-10-14)


### Features

* recheck secondary beeps, review fixtures on the phone; Höstfinalen XI in the corpus ([#1485](https://github.com/mandakan/splitsmith/issues/1485)) ([0de03a4](https://github.com/mandakan/splitsmith/commit/0de03a48025bf9ac46e14beefcb8a2a944e245af))

## [0.72.0](https://github.com/mandakan/splitsmith/compare/v0.71.2...v0.72.0) (2026-10-14)


### Features

* **lab:** review fixtures in the Audit page; HFO Masters 2026 reviewed ([#1482](https://github.com/mandakan/splitsmith/issues/1482)) ([34ddd73](https://github.com/mandakan/splitsmith/commit/34ddd732d3aa9765457256069e2162260b29ce52))


### Bug Fixes

* **audit:** Seat looks for a shot's foot from this stage's placement ([#1484](https://github.com/mandakan/splitsmith/issues/1484)) ([cdafc60](https://github.com/mandakan/splitsmith/commit/cdafc60027a44daf3553c6b03d5e5b248fb6de8b))

## [0.71.2](https://github.com/mandakan/splitsmith/compare/v0.71.1...v0.71.2) (2026-10-14)


### Bug Fixes

* **audio:** requests read derived media, jobs make it ([#1480](https://github.com/mandakan/splitsmith/issues/1480)) ([28ff9ed](https://github.com/mandakan/splitsmith/commit/28ff9edbf206c623c24d259423e70aaac6b729b6))

## [0.71.1](https://github.com/mandakan/splitsmith/compare/v0.71.0...v0.71.1) (2026-10-13)


### Bug Fixes

* **timeline:** keep the waveform under its markers at the end of a zoomed band ([#1478](https://github.com/mandakan/splitsmith/issues/1478)) ([2d50cf8](https://github.com/mandakan/splitsmith/commit/2d50cf8b6256af9f83c3cdb69e2af276a62c33aa))

## [0.71.0](https://github.com/mandakan/splitsmith/compare/v0.70.0...v0.71.0) (2026-10-13)


### Features

* **audit:** beep review says when the beep sits 20 ms or more from the tone's start ([#1475](https://github.com/mandakan/splitsmith/issues/1475)) ([34401af](https://github.com/mandakan/splitsmith/commit/34401af2ff408b3a06252a1534efa510f2b1d0a3))
* **audit:** Earlier rise steps a shot back to the blast; Q peeks like P ([#1476](https://github.com/mandakan/splitsmith/issues/1476)) ([056455e](https://github.com/mandakan/splitsmith/commit/056455e3f1821287b5751f0e1ea3d4c9c655d894))

## [0.70.0](https://github.com/mandakan/splitsmith/compare/v0.69.1...v0.70.0) (2026-10-13)


### Features

* **audit:** beep review draws the beep in 1 ms detail and snaps it to the tone's start ([#1474](https://github.com/mandakan/splitsmith/issues/1474)) ([c6e6602](https://github.com/mandakan/splitsmith/commit/c6e660282ebed15c2b30277caa0d7b0dcbd37d99))


### Bug Fixes

* **raster:** wait for the next frame before retrying a transient screenshot failure ([#1472](https://github.com/mandakan/splitsmith/issues/1472)) ([04cc2dc](https://github.com/mandakan/splitsmith/commit/04cc2dc41fc3e0788b585a181908a2a6a4e94fd2))

## [0.69.1](https://github.com/mandakan/splitsmith/compare/v0.69.0...v0.69.1) (2026-10-13)


### Bug Fixes

* **audit:** a saved waveform is served only for the WAV it was computed from ([#1470](https://github.com/mandakan/splitsmith/issues/1470)) ([504e670](https://github.com/mandakan/splitsmith/commit/504e6703e14d50dec6db409e724d2751e5ed2b1b))

## [0.69.0](https://github.com/mandakan/splitsmith/compare/v0.68.0...v0.69.0) (2026-10-13)


### Features

* **audit:** the phone's zoomed lane sits above the whole-stage waveform ([#1468](https://github.com/mandakan/splitsmith/issues/1468)) ([d4b018b](https://github.com/mandakan/splitsmith/commit/d4b018be83c890552dae6693da1ce4325cbdd300))


### Build / CI

* run the Python suite as four parallel shards; skip the suites a PR cannot affect ([#1467](https://github.com/mandakan/splitsmith/issues/1467)) ([6fd857f](https://github.com/mandakan/splitsmith/commit/6fd857f4c7dda34860da799a271afbe44c6ea0c2))

## [0.68.0](https://github.com/mandakan/splitsmith/compare/v0.67.1...v0.68.0) (2026-10-13)


### Features

* **audit:** Save & next, a shooter and stage picker, and Back to where you came from on the phone ([#1465](https://github.com/mandakan/splitsmith/issues/1465)) ([2b04172](https://github.com/mandakan/splitsmith/commit/2b041727d9242fae646d99883dc7a73cf9eedaf1))

## [0.67.1](https://github.com/mandakan/splitsmith/compare/v0.67.0...v0.67.1) (2026-10-13)


### Bug Fixes

* **audit:** phone Audit taps without playing, drags across rows, holds its layout, loop follows the shot ([#1462](https://github.com/mandakan/splitsmith/issues/1462)) ([8e0748b](https://github.com/mandakan/splitsmith/commit/8e0748b6e70e187c89ac6af2a48ce76a5c64edf5))

## [0.67.0](https://github.com/mandakan/splitsmith/compare/v0.66.1...v0.67.0) (2026-10-12)


### Features

* **audit:** Seat, Seat all and rise-foot snapping on the phone ([#1460](https://github.com/mandakan/splitsmith/issues/1460)) ([634a291](https://github.com/mandakan/splitsmith/commit/634a29151899db399271e29a8aa0774b0a4bc56e))

## [0.66.1](https://github.com/mandakan/splitsmith/compare/v0.66.0...v0.66.1) (2026-10-12)


### Bug Fixes

* **media:** derived media heals itself (only valid files published, legacy caches renamed, files over flags) ([#1456](https://github.com/mandakan/splitsmith/issues/1456)) ([cd45354](https://github.com/mandakan/splitsmith/commit/cd45354ddc79966b5d8f219985eb9432b6783320))

## [0.66.0](https://github.com/mandakan/splitsmith/compare/v0.65.4...v0.66.0) (2026-10-12)


### Features

* **audit:** place shots on their rise foot, at any zoom, and seat them on it ([#1454](https://github.com/mandakan/splitsmith/issues/1454)) ([86544b4](https://github.com/mandakan/splitsmith/commit/86544b40b4d6a01df268124b446a01f01048abf6))
* **lab:** Promote stages shows which fixtures their audits have moved on from ([#1452](https://github.com/mandakan/splitsmith/issues/1452)) ([c2000ae](https://github.com/mandakan/splitsmith/commit/c2000aefda411703ee35c79935dd9fd80e6e915e))

## [0.65.4](https://github.com/mandakan/splitsmith/compare/v0.65.3...v0.65.4) (2026-10-12)


### Bug Fixes

* **video:** a paused player in Safari always sits on a frame ([#1449](https://github.com/mandakan/splitsmith/issues/1449)) ([aebe86d](https://github.com/mandakan/splitsmith/commit/aebe86d303ddaf645b3d2cdad4ec8b8386c86cc0))

## [0.65.3](https://github.com/mandakan/splitsmith/compare/v0.65.2...v0.65.3) (2026-10-12)


### Bug Fixes

* **video:** Safari shows a stage video's first frame before Play ([#1446](https://github.com/mandakan/splitsmith/issues/1446)) ([c0b7588](https://github.com/mandakan/splitsmith/commit/c0b75885e70af63fb66543426fb4d37cc5dcaec1))

## [0.65.2](https://github.com/mandakan/splitsmith/compare/v0.65.1...v0.65.2) (2026-10-12)


### Bug Fixes

* **audit:** the phone's whole-stage waveform sits under its shot marks ([#1443](https://github.com/mandakan/splitsmith/issues/1443)) ([d15e412](https://github.com/mandakan/splitsmith/commit/d15e412b668cc62400c89c2036e7b35e2fcb0eea))
* **breakdown:** an arrow nudge seeks to the edge it moved ([#1437](https://github.com/mandakan/splitsmith/issues/1437)) ([efc91c1](https://github.com/mandakan/splitsmith/commit/efc91c1476e582cca0e155dadeb6fb5872eec70d))
* **breakdown:** the video follows a dragged region edge; snapping can be turned off ([#1440](https://github.com/mandakan/splitsmith/issues/1440)) ([#1441](https://github.com/mandakan/splitsmith/issues/1441)) ([f0ac86d](https://github.com/mandakan/splitsmith/commit/f0ac86d6dd2984ca622c2121398d0af0f1d2a065))
* **sync:** media uploads wait long enough for a part on a home uplink ([#1445](https://github.com/mandakan/splitsmith/issues/1445)) ([3e33668](https://github.com/mandakan/splitsmith/commit/3e33668a73684fcbe43923d05fb58e4ed82eb757))

## [0.65.1](https://github.com/mandakan/splitsmith/compare/v0.65.0...v0.65.1) (2026-10-11)


### Bug Fixes

* **cards:** logos never collide, cover text or upscale; upright cards keep out of the safe area ([#1436](https://github.com/mandakan/splitsmith/issues/1436)) ([582bb2c](https://github.com/mandakan/splitsmith/commit/582bb2c82fe0dd7de443d9464ab6725f766e359a))
* **overlay:** the HUD never runs late on a clip that starts less than the pre-buffer before the beep ([#1430](https://github.com/mandakan/splitsmith/issues/1430)) ([#1434](https://github.com/mandakan/splitsmith/issues/1434)) ([42420ac](https://github.com/mandakan/splitsmith/commit/42420ac8dc3b8d1bbcd1123384084835eb7aacb0))

## [0.65.0](https://github.com/mandakan/splitsmith/compare/v0.64.1...v0.65.0) (2026-10-11)


### Features

* **audit:** flag a stage time the audit disagrees with, and show where the timer stopped ([#1313](https://github.com/mandakan/splitsmith/issues/1313)) ([d7ffc3c](https://github.com/mandakan/splitsmith/commit/d7ffc3cdd38e03da2c75a99c367cfcc25fd7db6a))
* **audit:** the beep step on the full-width timeline ([#1352](https://github.com/mandakan/splitsmith/issues/1352)) ([1eff01a](https://github.com/mandakan/splitsmith/commit/1eff01aca7282800245644223df24d2b8bbf344c))
* **audit:** the other cameras show as a PiP inset ([#1407](https://github.com/mandakan/splitsmith/issues/1407)) ([#1416](https://github.com/mandakan/splitsmith/issues/1416)) ([be3d891](https://github.com/mandakan/splitsmith/commit/be3d891618c96b61173a28a4b2c30ec5d041f2de))
* **audit:** the phone's Video dialog stacks the other camera ([#1410](https://github.com/mandakan/splitsmith/issues/1410)) ([#1423](https://github.com/mandakan/splitsmith/issues/1423)) ([0b29f26](https://github.com/mandakan/splitsmith/commit/0b29f26a11f82514fedcabdf34ab05747847ea2a))
* **audit:** the transport, camera label and legend live in the timeline band header ([#1359](https://github.com/mandakan/splitsmith/issues/1359)) ([#1404](https://github.com/mandakan/splitsmith/issues/1404)) ([df4fe88](https://github.com/mandakan/splitsmith/commit/df4fe88c7080f04cd38f35a9c2417147a5d4cefa))
* **audit:** the waveform, markers and pins on the full-width timeline ([#1352](https://github.com/mandakan/splitsmith/issues/1352)) ([beb5a11](https://github.com/mandakan/splitsmith/commit/beb5a11153f93c45cf72ff3f02f11ae8e133a732))
* **breakdown:** a fixed-workspace editor for regions and intervals ([#1371](https://github.com/mandakan/splitsmith/issues/1371)) ([9f75e83](https://github.com/mandakan/splitsmith/commit/9f75e83e561e3a978800c1076df6501f8bf0870a))
* **breakdown:** an inspector that folds and a splitter above the band ([#1372](https://github.com/mandakan/splitsmith/issues/1372), [#1373](https://github.com/mandakan/splitsmith/issues/1373)) ([75f1d67](https://github.com/mandakan/splitsmith/commit/75f1d676989728af847e3169e3879d66e3743d65))
* **coach:** a full-width zoomable timeline with the stage audio ([#1352](https://github.com/mandakan/splitsmith/issues/1352)) ([7bf03ef](https://github.com/mandakan/splitsmith/commit/7bf03ef49cbbe8eaf0b7a977624f4ee832ab45c9))
* **coach:** Coach and Breakdown show a second camera as a PiP inset ([#1409](https://github.com/mandakan/splitsmith/issues/1409)) ([#1418](https://github.com/mandakan/splitsmith/issues/1418)) ([f6ee17d](https://github.com/mandakan/splitsmith/commit/f6ee17d8539fd0079d013ddf4dec503bf7e2945e))
* **coach:** Coach becomes the review page ([#1374](https://github.com/mandakan/splitsmith/issues/1374), [#1375](https://github.com/mandakan/splitsmith/issues/1375), [#1376](https://github.com/mandakan/splitsmith/issues/1376), [#1377](https://github.com/mandakan/splitsmith/issues/1377)) ([#1392](https://github.com/mandakan/splitsmith/issues/1392)) ([fc25d7c](https://github.com/mandakan/splitsmith/commit/fc25d7ccce043e2540210b1d8f29e19d8e259b24))
* **coach:** exposed reload time replaces overhang ([#1328](https://github.com/mandakan/splitsmith/issues/1328)) ([e0692ef](https://github.com/mandakan/splitsmith/commit/e0692efde59eb7cd3e32474b37df81f430712516))
* **coach:** stage events and the lane editor ([#1312](https://github.com/mandakan/splitsmith/issues/1312)) ([cbe0e9e](https://github.com/mandakan/splitsmith/commit/cbe0e9ef76627a48fd524fcd8da255583c0d450f))
* **detect:** report shots at the rise foot, score at the detector's own walk ([#1386](https://github.com/mandakan/splitsmith/issues/1386)) ([82c3795](https://github.com/mandakan/splitsmith/commit/82c3795ec06cb7275f9b3a6358c26aa8e6ab6b17))
* **ensemble:** retrain voter C with the Höstfinalen headcam fixtures ([#1355](https://github.com/mandakan/splitsmith/issues/1355)) ([b6e74c8](https://github.com/mandakan/splitsmith/commit/b6e74c82f661a271e59b8f1796791189fd97b3f8))
* **ensemble:** stage-relative features for voter C ([#1357](https://github.com/mandakan/splitsmith/issues/1357)) ([2a91e72](https://github.com/mandakan/splitsmith/commit/2a91e72061bec216589387d2bfcf05349b140bdf))
* **export:** a designed YouTube thumbnail card ([#1343](https://github.com/mandakan/splitsmith/issues/1343)) ([1cf861b](https://github.com/mandakan/splitsmith/commit/1cf861b200a11a5b0927a70557fed92a435b2244))
* **export:** an end screen closing card and your brand over the footage ([#1344](https://github.com/mandakan/splitsmith/issues/1344)) ([a39aa0b](https://github.com/mandakan/splitsmith/commit/a39aa0b36a673bf9ac799faf803755637cd18c6a))
* **export:** logo spots, your brand on the wipe and the shooter's logo on the summaries ([#1342](https://github.com/mandakan/splitsmith/issues/1342)) ([db87351](https://github.com/mandakan/splitsmith/commit/db87351740c13a84098b1dbacd4230f6badca8d6))
* **export:** pick an overlay style on the Export page (slice 3b) ([#1309](https://github.com/mandakan/splitsmith/issues/1309)) ([2d0b6da](https://github.com/mandakan/splitsmith/commit/2d0b6dae341c6f713848f563c4c75e60a4eeee8e))
* **lab:** every secondary angle as a needs-review fixture, audio in R2 ([#1367](https://github.com/mandakan/splitsmith/issues/1367)) ([fef6ac3](https://github.com/mandakan/splitsmith/commit/fef6ac3f94e5bfd57e08873763c309b52d3f1082))
* **lab:** review inventory points at shots whose leading edge disagrees; camera timing findings ([#1384](https://github.com/mandakan/splitsmith/issues/1384)) ([05d2f0b](https://github.com/mandakan/splitsmith/commit/05d2f0b3a52668a49540d8d480f25184a99f1023))
* **lab:** review queue puts doubtful shot times first; Mark reviewed in the editor ([#1382](https://github.com/mandakan/splitsmith/issues/1382)) ([d971c38](https://github.com/mandakan/splitsmith/commit/d971c386c34eae2749ffdf5cf969fde1c546ef06))
* **lab:** step through a fixture's shot times one key per disagreement ([#1389](https://github.com/mandakan/splitsmith/issues/1389)) ([b8de8ef](https://github.com/mandakan/splitsmith/commit/b8de8ef3ef65cb79c8add1d157c31fa403c1c9ca))
* **looks:** looks check and a starter for overlay styles (slice 4) ([#1311](https://github.com/mandakan/splitsmith/issues/1311)) ([69bf728](https://github.com/mandakan/splitsmith/commit/69bf7286b24eb8c4c0acd5008531816bd7da8526))
* **looks:** Pips, Ticker, Timeline and Minimal HUD styles (slice 2) ([#1307](https://github.com/mandakan/splitsmith/issues/1307)) ([00e230e](https://github.com/mandakan/splitsmith/commit/00e230ea0bb706dc228b7dc7ce9ee342686223e6))
* **overlay:** overlay styles on the export requests, presets and catalog (slice 3a) ([#1308](https://github.com/mandakan/splitsmith/issues/1308)) ([dc12f53](https://github.com/mandakan/splitsmith/commit/dc12f5375acbe98fbb96a852cb2929aad31d8a41))
* **overlay:** speed colours off by default, with an explanation on the Export page ([#1315](https://github.com/mandakan/splitsmith/issues/1315)) ([309a968](https://github.com/mandakan/splitsmith/commit/309a968ea89a31a21b6ae031148efb63ce9835dc))
* **overlay:** stage events in videos and exports ([#1320](https://github.com/mandakan/splitsmith/issues/1320)) ([049ff97](https://github.com/mandakan/splitsmith/commit/049ff97f91623cc5ed969159a0d2eaa39bb722f8))
* **overlay:** template HUD styles, slice 1 (engine + Plate) ([#1306](https://github.com/mandakan/splitsmith/issues/1306)) ([b8ea064](https://github.com/mandakan/splitsmith/commit/b8ea064fc24b67eca47637f2cad02eb6851a8351))
* **overlay:** the live HUD keeps out of the upright safe area ([#1394](https://github.com/mandakan/splitsmith/issues/1394)) ([#1426](https://github.com/mandakan/splitsmith/issues/1426)) ([a82d75c](https://github.com/mandakan/splitsmith/commit/a82d75ca5d9b711d65b79d8e1b8b59563ec890a9))
* place shots to the millisecond in Audit and fixture review ([#1368](https://github.com/mandakan/splitsmith/issues/1368)) ([7785da4](https://github.com/mandakan/splitsmith/commit/7785da4e7f7d6d07aa4bd5733dc1995d1bac2485))
* **preview:** show where each logo goes with labelled placeholders ([#1317](https://github.com/mandakan/splitsmith/issues/1317)) ([a996a41](https://github.com/mandakan/splitsmith/commit/a996a41d9d72e607fac29f38b436acbe79a5721e))
* **shooters:** a Shooters page, an account menu, and the shooter book wins ([#1318](https://github.com/mandakan/splitsmith/issues/1318)) ([f650e0f](https://github.com/mandakan/splitsmith/commit/f650e0f61e6bf4489ba25c44cbb2b5048afc6b5c))
* **splits:** the stage page shows the other camera as a PiP inset ([#1408](https://github.com/mandakan/splitsmith/issues/1408)) ([#1414](https://github.com/mandakan/splitsmith/issues/1414)) ([1a02fc2](https://github.com/mandakan/splitsmith/commit/1a02fc2f0def26c685b6691500931467ad92684a))
* **summary:** upright compare-grid summaries ([#1394](https://github.com/mandakan/splitsmith/issues/1394)) ([#1427](https://github.com/mandakan/splitsmith/issues/1427)) ([0dd5a8f](https://github.com/mandakan/splitsmith/commit/0dd5a8fd36bca713e3201a11a50c02720c060b72))
* **summary:** upright single-shooter summary cards and the upright safe area ([#1394](https://github.com/mandakan/splitsmith/issues/1394)) ([#1424](https://github.com/mandakan/splitsmith/issues/1424)) ([92c42c5](https://github.com/mandakan/splitsmith/commit/92c42c5746734fa1245ccf58855476d8aefc91ae))
* **ui:** the PipView primitive for picture-in-picture cameras ([#1406](https://github.com/mandakan/splitsmith/issues/1406)) ([#1413](https://github.com/mandakan/splitsmith/issues/1413)) ([ddeac6b](https://github.com/mandakan/splitsmith/commit/ddeac6b465049068b6b580d4bf73e0ab6b0ba320))
* **you:** a guide to where each logo goes ([#1319](https://github.com/mandakan/splitsmith/issues/1319)) ([ebc9176](https://github.com/mandakan/splitsmith/commit/ebc91766add78e3c800da3e786126a3dc63190f5))


### Bug Fixes

* **audit:** beep picker cleanup after the beep step moved onto the band ([#1360](https://github.com/mandakan/splitsmith/issues/1360)) ([#1398](https://github.com/mandakan/splitsmith/issues/1398)) ([6c84bca](https://github.com/mandakan/splitsmith/commit/6c84bcaf984e73645db717939601771c70c6fbb4))
* **audit:** finish goes to Splits, and a refused save no longer drops edits ([#1314](https://github.com/mandakan/splitsmith/issues/1314)) ([ae5cbe3](https://github.com/mandakan/splitsmith/commit/ae5cbe33e5d0f666a90e5789972c637559781ccc))
* **audit:** the phone's shot video opens at the shot it was pressed on ([#1419](https://github.com/mandakan/splitsmith/issues/1419)) ([#1420](https://github.com/mandakan/splitsmith/issues/1420)) ([1778480](https://github.com/mandakan/splitsmith/commit/1778480a3ca50214835248628216fd3454607a49))
* **coach:** a failed region save says so inline ([#1346](https://github.com/mandakan/splitsmith/issues/1346)) ([76277e7](https://github.com/mandakan/splitsmith/commit/76277e7ddf33a493749e5881450bb52438afb8eb))
* **coach:** a no-op drag or a blocked nudge does not save ([#1325](https://github.com/mandakan/splitsmith/issues/1325)) ([8f1825d](https://github.com/mandakan/splitsmith/commit/8f1825d0f42d4db68d5a80a718679af6bb1a3dd9))
* **coach:** a stage without a name is clickable, and the proposal label fits ([#1349](https://github.com/mandakan/splitsmith/issues/1349)) ([4910bb6](https://github.com/mandakan/splitsmith/commit/4910bb63ff1a1bf129c203d90403259d7148cbf7))
* **coach:** a touch drag on a lane is an edit, never a pan ([#1326](https://github.com/mandakan/splitsmith/issues/1326)) ([9f3f105](https://github.com/mandakan/splitsmith/commit/9f3f105cfb3a56213fe61bcbdd0baf3ff0516e2b))
* **coach:** an in-flight region save never reverts or drops an edit ([#1345](https://github.com/mandakan/splitsmith/issues/1345)) ([8c9bf1f](https://github.com/mandakan/splitsmith/commit/8c9bf1f7865bd8f043032e31a5a05e0070371a1b))
* **coach:** reload proposals follow the round count ([#1350](https://github.com/mandakan/splitsmith/issues/1350)) ([eb5be1a](https://github.com/mandakan/splitsmith/commit/eb5be1a077445fec31af04c780f4036269f0234c))
* **coach:** the lane editor works from the keyboard and reads out its regions ([#1327](https://github.com/mandakan/splitsmith/issues/1327)) ([740b68e](https://github.com/mandakan/splitsmith/commit/740b68e1f3a9c12ab98763ad967bc212c4009766))
* **coach:** the stat strip's region figures update instantly ([#1347](https://github.com/mandakan/splitsmith/issues/1347)) ([f64c3c4](https://github.com/mandakan/splitsmith/commit/f64c3c40d9ede79ec32b0372142f4c06ae1cbe42))
* **compare:** the grid's tile counter never runs into the clock ([#1421](https://github.com/mandakan/splitsmith/issues/1421)) ([#1425](https://github.com/mandakan/splitsmith/issues/1425)) ([5f4347b](https://github.com/mandakan/splitsmith/commit/5f4347b79c8941d13c296914290f297ca0987931))
* **events:** proposals never classify, reads never write, seeding never 500s ([#1429](https://github.com/mandakan/splitsmith/issues/1429)) ([50b3794](https://github.com/mandakan/splitsmith/commit/50b37941435b628889a0cdbb5a38823d7ebc7cd8))
* **export:** overlay reuse follows the Look's palette and faces; the CLI match export uses the rule ([#1403](https://github.com/mandakan/splitsmith/issues/1403)) ([#1412](https://github.com/mandakan/splitsmith/issues/1412)) ([b7dc8a9](https://github.com/mandakan/splitsmith/commit/b7dc8a976ce8cf3fa7ff57e9721ffd74c49e2890))
* **looks:** a copied Look draws the current shipped cards, and old copies can catch up ([#1316](https://github.com/mandakan/splitsmith/issues/1316)) ([cbcb7f1](https://github.com/mandakan/splitsmith/commit/cbcb7f190389b81193c3ff3b85e03db1f803351d))
* **looks:** template caches follow the shared scripts; one HUD helper script ([#1337](https://github.com/mandakan/splitsmith/issues/1337), [#1338](https://github.com/mandakan/splitsmith/issues/1338), [#1339](https://github.com/mandakan/splitsmith/issues/1339)) ([#1401](https://github.com/mandakan/splitsmith/issues/1401)) ([b905f92](https://github.com/mandakan/splitsmith/commit/b905f92ed655ce5f1c5d5d171af006792040f848))
* **looks:** the editor no longer offers the unused slow-split colour ([#1340](https://github.com/mandakan/splitsmith/issues/1340)) ([#1396](https://github.com/mandakan/splitsmith/issues/1396)) ([3461d2d](https://github.com/mandakan/splitsmith/commit/3461d2de2a4b28dbff5dfbd512cdb200eb760588))
* **mcp:** the detect_shots reset shares the server's reset rule ([#1380](https://github.com/mandakan/splitsmith/issues/1380)) ([#1399](https://github.com/mandakan/splitsmith/issues/1399)) ([f654bd7](https://github.com/mandakan/splitsmith/commit/f654bd7ddefafd57353b24e104ad040e64dcba31))
* **share:** share links never carry shot notes from the distributions route ([#1390](https://github.com/mandakan/splitsmith/issues/1390)) ([424529e](https://github.com/mandakan/splitsmith/commit/424529e9c985aa2b93b9d643b926f5ba9a53b19d))
* **shell:** a stage picked in the sidebar stays on the page you are on ([#1348](https://github.com/mandakan/splitsmith/issues/1348)) ([115834a](https://github.com/mandakan/splitsmith/commit/115834a201324a3fddebc6cee0e95a53660cba1a))
* stage events server hygiene ([#1329](https://github.com/mandakan/splitsmith/issues/1329) [#1330](https://github.com/mandakan/splitsmith/issues/1330) [#1331](https://github.com/mandakan/splitsmith/issues/1331) [#1332](https://github.com/mandakan/splitsmith/issues/1332) [#1333](https://github.com/mandakan/splitsmith/issues/1333)) ([8513853](https://github.com/mandakan/splitsmith/commit/851385381ea7e36e51552bb8bb097064e56e67ea))
* **summary:** a dense upright grid hold never runs one split figure into the next ([#1417](https://github.com/mandakan/splitsmith/issues/1417)) ([#1422](https://github.com/mandakan/splitsmith/issues/1422)) ([ec534de](https://github.com/mandakan/splitsmith/commit/ec534de411d5b3dd06196e2a0cf109859b0e3234))
* Timeline, Ticker and the match summary on upright video ([#1334](https://github.com/mandakan/splitsmith/issues/1334), [#1335](https://github.com/mandakan/splitsmith/issues/1335), [#1336](https://github.com/mandakan/splitsmith/issues/1336)) ([#1395](https://github.com/mandakan/splitsmith/issues/1395)) ([178d47d](https://github.com/mandakan/splitsmith/commit/178d47daa84bffbba436b14e09b5a46e329ec0ba))
* **timeline:** a sideways swipe on a timeline page never navigates back ([e233d26](https://github.com/mandakan/splitsmith/commit/e233d2637495875808c4a5793738ddbe1c228f80))
* **you:** a first edit on Your look is never undone by the form's load ([#1364](https://github.com/mandakan/splitsmith/issues/1364)) ([#1397](https://github.com/mandakan/splitsmith/issues/1397)) ([c8ba221](https://github.com/mandakan/splitsmith/commit/c8ba22149990bab3ad3c61f5579be2982ec050a7))


### Documentation

* the Breakdown and Coach review design ([#1378](https://github.com/mandakan/splitsmith/issues/1378)) ([#1393](https://github.com/mandakan/splitsmith/issues/1393)) ([43b9578](https://github.com/mandakan/splitsmith/commit/43b95782decb317e79812e56110d1bb4ff506883))

## [0.64.1](https://github.com/mandakan/splitsmith/compare/v0.64.0...v0.64.1) (2026-10-08)


### Bug Fixes

* **identity:** the roster and title page show the shooter book's look ([#1303](https://github.com/mandakan/splitsmith/issues/1303)) ([53f2c2c](https://github.com/mandakan/splitsmith/commit/53f2c2c486d89f5974f6c8ed8c59f5cbd2dcc913))

## [0.64.0](https://github.com/mandakan/splitsmith/compare/v0.63.0...v0.64.0) (2026-10-08)


### Features

* **compare:** a match summary card on the grid MP4 ([#1300](https://github.com/mandakan/splitsmith/issues/1300)) ([406fe4e](https://github.com/mandakan/splitsmith/commit/406fe4ed5623c60db2245cf625a1f16dfb52c17d))
* **export:** a match summary card at the end of the video ([#1298](https://github.com/mandakan/splitsmith/issues/1298)) ([3e46937](https://github.com/mandakan/splitsmith/commit/3e46937156216c5c0c7834791f90d1aab09cf3c1))
* **hosted:** the shooter book and account brand on splitsmith.app ([#1302](https://github.com/mandakan/splitsmith/issues/1302)) ([d51b550](https://github.com/mandakan/splitsmith/commit/d51b5502c15c92fb30648b9c7e05880cc85fa328))
* **identity:** You, your brand and the shooter book (local) ([#1301](https://github.com/mandakan/splitsmith/issues/1301)) ([31d2c2f](https://github.com/mandakan/splitsmith/commit/31d2c2f78b570e744bd8512cbe55b4ba2948feeb))

## [0.63.0](https://github.com/mandakan/splitsmith/compare/v0.62.0...v0.63.0) (2026-10-07)


### Features

* **identity:** a shooter's club line from the scoreboard ([#1292](https://github.com/mandakan/splitsmith/issues/1292)) ([bc25281](https://github.com/mandakan/splitsmith/commit/bc25281c670b4c17ec3b6291513f665a6622f707))
* **looks:** "Made with splitsmith" on the closing card ([#1296](https://github.com/mandakan/splitsmith/issues/1296)) ([4904ca3](https://github.com/mandakan/splitsmith/commit/4904ca37306137ba493378f56e986662abf696b8))
* **looks:** event logo as the centrepiece, your brand in the corner ([#1295](https://github.com/mandakan/splitsmith/issues/1295)) ([e454875](https://github.com/mandakan/splitsmith/commit/e4548755c92464fb384980e5aaa490d3f52f35cc))
* **looks:** your brand on the title page and the closing card ([#1293](https://github.com/mandakan/splitsmith/issues/1293)) ([02841be](https://github.com/mandakan/splitsmith/commit/02841bef190691eb1d5dbc3ab38249aff17c561c))


### Documentation

* custom Look templates are desktop only ([#1297](https://github.com/mandakan/splitsmith/issues/1297)) ([90d596d](https://github.com/mandakan/splitsmith/commit/90d596d7a5b30a12686796cbb398761b829b80a6))

## [0.62.0](https://github.com/mandakan/splitsmith/compare/v0.61.0...v0.62.0) (2026-10-07)


### Features

* **looks:** a Look editor that says what it is doing ([#1290](https://github.com/mandakan/splitsmith/issues/1290)) ([c7f05e1](https://github.com/mandakan/splitsmith/commit/c7f05e1f20d7f9ac1a28937a873bc47faa42feba))
* **looks:** Make your own Look, from the Look row ([#1291](https://github.com/mandakan/splitsmith/issues/1291)) ([36b16c1](https://github.com/mandakan/splitsmith/commit/36b16c167c1651aaeb893d5d11e7643b3f803eb6))


### Bug Fixes

* **hosted:** Look previews on a desktop mirror were refused as edits ([#1287](https://github.com/mandakan/splitsmith/issues/1287)) ([e3790a5](https://github.com/mandakan/splitsmith/commit/e3790a5b055939a20c7f68487c88c7a6136ea447))

## [0.61.0](https://github.com/mandakan/splitsmith/compare/v0.60.0...v0.61.0) (2026-10-07)


### Features

* **app:** What's new, in-app release notes written for users ([#1274](https://github.com/mandakan/splitsmith/issues/1274)) ([51540a9](https://github.com/mandakan/splitsmith/commit/51540a97b6d1b4b0094575168bbcc006b0f3a224))
* **beep:** per-candidate ranking features, ranking unchanged ([#949](https://github.com/mandakan/splitsmith/issues/949)) ([#1251](https://github.com/mandakan/splitsmith/issues/1251)) ([b9d6737](https://github.com/mandakan/splitsmith/commit/b9d67378dca8f0ccbb8682ed13487b66f617fbdf))
* **beep:** rank beep candidates with the learned ranker; auto-trust at 0.97 ([#949](https://github.com/mandakan/splitsmith/issues/949)) ([#1261](https://github.com/mandakan/splitsmith/issues/1261)) ([2edf7cb](https://github.com/mandakan/splitsmith/commit/2edf7cb016440805e1fc45ebcbaa118abcdabd6f))
* **beep:** ranker trainer and the out-of-fold report ([#949](https://github.com/mandakan/splitsmith/issues/949)) ([#1252](https://github.com/mandakan/splitsmith/issues/1252)) ([ffa00d8](https://github.com/mandakan/splitsmith/commit/ffa00d8c4ae7f3ae8d88b82074a57c3136edf9c3))
* **compare:** the grid render reuses unchanged segments from the render cache ([#1284](https://github.com/mandakan/splitsmith/issues/1284)) ([91a4185](https://github.com/mandakan/splitsmith/commit/91a4185f1e1b67424e6e693e71614831be2c7a0e))
* **export:** moving previews of animated cards and stings ([#1249](https://github.com/mandakan/splitsmith/issues/1249)) ([#1281](https://github.com/mandakan/splitsmith/issues/1281)) ([807d902](https://github.com/mandakan/splitsmith/commit/807d9022f3919bbf25aceaf3578693f9f74727fc))
* **export:** warn before rendering when the chosen Look's templates fail ([#1276](https://github.com/mandakan/splitsmith/issues/1276)) ([#1280](https://github.com/mandakan/splitsmith/issues/1280)) ([2885d86](https://github.com/mandakan/splitsmith/commit/2885d861179e526982a7bbc6a50ed415cf4142cd))
* **gallery:** the Look gallery fed from the Looks API, per-slot variants, looping previews ([#1246](https://github.com/mandakan/splitsmith/issues/1246)) ([#1258](https://github.com/mandakan/splitsmith/issues/1258)) ([4db873c](https://github.com/mandakan/splitsmith/commit/4db873cdafb2986df8c7cbe4c06931e1723b4016))
* **grid-transitions:** MP4 transitions on the compare grid ([#1244](https://github.com/mandakan/splitsmith/issues/1244)) ([#1256](https://github.com/mandakan/splitsmith/issues/1256)) ([0d41488](https://github.com/mandakan/splitsmith/commit/0d414881bdf8afdc3c9620efe24d68a23ab7a262))
* **identity:** a shooter's accent and logo on Compare and the share views ([#1249](https://github.com/mandakan/splitsmith/issues/1249)) ([#1282](https://github.com/mandakan/splitsmith/issues/1282)) ([344cdc1](https://github.com/mandakan/splitsmith/commit/344cdc149d38c0033c68dcf43d646ce0a4d476fb))
* **identity:** per-shooter identity: accent, club logo, club line ([#1243](https://github.com/mandakan/splitsmith/issues/1243)) ([#1254](https://github.com/mandakan/splitsmith/issues/1254)) ([52b748a](https://github.com/mandakan/splitsmith/commit/52b748a3c33cc5623baf14c26e582283e34c81d5))
* **looks:** a Look's own font file, on the desktop ([#1272](https://github.com/mandakan/splitsmith/issues/1272)) ([#1285](https://github.com/mandakan/splitsmith/issues/1285)) ([54dd3e5](https://github.com/mandakan/splitsmith/commit/54dd3e51e0fb20bcde7662da8bb0a5fcf951a03b))
* **looks:** animated templates, the rise variant and motion segments ([#1242](https://github.com/mandakan/splitsmith/issues/1242)) ([#1253](https://github.com/mandakan/splitsmith/issues/1253)) ([213077e](https://github.com/mandakan/splitsmith/commit/213077e7ba52312a6cdef2007c0bc883e7b90017))
* **looks:** choose a Look's fonts from a bundled set ([#1272](https://github.com/mandakan/splitsmith/issues/1272)) ([#1279](https://github.com/mandakan/splitsmith/issues/1279)) ([2836343](https://github.com/mandakan/splitsmith/commit/283634301118224ee1749593d1c41fbb7e2333df))
* **looks:** palette suggestions from colour theory, the footage and the logo ([#1273](https://github.com/mandakan/splitsmith/issues/1273)) ([#1277](https://github.com/mandakan/splitsmith/issues/1277)) ([7132d6b](https://github.com/mandakan/splitsmith/commit/7132d6b4575b8008e4e65def08b7e4ea3f06182a))
* **looks:** per-account Look storage, local folders and hosted rows ([#1263](https://github.com/mandakan/splitsmith/issues/1263)) ([#1270](https://github.com/mandakan/splitsmith/issues/1270)) ([f78ccac](https://github.com/mandakan/splitsmith/commit/f78ccac1b77668db60f3abe808b5edd9efcfc369))
* **looks:** templates load in a sandbox ([#1266](https://github.com/mandakan/splitsmith/issues/1266)) ([#1286](https://github.com/mandakan/splitsmith/issues/1286)) ([084cd59](https://github.com/mandakan/splitsmith/commit/084cd599eb278985ddf902fabe3880ba11dee85d))
* **looks:** the authoring guide, four starters and splitsmith looks list | new | check | preview ([#1262](https://github.com/mandakan/splitsmith/issues/1262)) ([#1269](https://github.com/mandakan/splitsmith/issues/1269)) ([061a2aa](https://github.com/mandakan/splitsmith/commit/061a2aaf4f5ae0cb617c0ff0532d8998157de78b))
* **looks:** the Look directory, two migrated Looks, cards through templates ([#1241](https://github.com/mandakan/splitsmith/issues/1241)) ([#1250](https://github.com/mandakan/splitsmith/issues/1250)) ([ad226ab](https://github.com/mandakan/splitsmith/commit/ad226ab2fe43f12230f7863c02787889856705dc))
* **looks:** the Look editor, palette, card styles and a draft preview ([#1264](https://github.com/mandakan/splitsmith/issues/1264)) ([#1271](https://github.com/mandakan/splitsmith/issues/1271)) ([f71d9bb](https://github.com/mandakan/splitsmith/commit/f71d9bbffa404f8791319c494e849513b463ec5b))
* **looks:** the template editor, HTML in CodeMirror with a live preview ([#1265](https://github.com/mandakan/splitsmith/issues/1265)) ([#1275](https://github.com/mandakan/splitsmith/issues/1275)) ([2d69054](https://github.com/mandakan/splitsmith/commit/2d69054bb90c90b4aeaa633d3fe0c33fd4a39ef9))
* **stings:** sting transitions, a Look template over the boundary segment ([#1245](https://github.com/mandakan/splitsmith/issues/1245)) ([#1257](https://github.com/mandakan/splitsmith/issues/1257)) ([0f0740b](https://github.com/mandakan/splitsmith/commit/0f0740bc21f6b79042573a49bcb63ced2188af1c))
* **transitions:** more transitions as families with a direction, served from one list ([#1259](https://github.com/mandakan/splitsmith/issues/1259)) ([#1260](https://github.com/mandakan/splitsmith/issues/1260)) ([fcb65bb](https://github.com/mandakan/splitsmith/commit/fcb65bbe4b2687b9b0484803c727270a9ce73715))
* **transitions:** MP4 transitions on a boundary segment, single-shooter renderer ([#1244](https://github.com/mandakan/splitsmith/issues/1244)) ([#1255](https://github.com/mandakan/splitsmith/issues/1255)) ([5798e6c](https://github.com/mandakan/splitsmith/commit/5798e6cf396d8b9d3b34edcc83ced99b7b26b560))


### Bug Fixes

* CI flakes and the looks command review notes ([#1283](https://github.com/mandakan/splitsmith/issues/1283)) ([8d8df8c](https://github.com/mandakan/splitsmith/commit/8d8df8c9f2989f12b994cf0acaaeae3a5f9242a3))
* **commands:** a late upload success on a lapsed cancel is recorded ([#1116](https://github.com/mandakan/splitsmith/issues/1116)) ([#1235](https://github.com/mandakan/splitsmith/issues/1235)) ([d954e89](https://github.com/mandakan/splitsmith/commit/d954e89d7d022291c633d7a9957e0a7739105e49))
* **export:** label the timeline length and the job time apart ([#934](https://github.com/mandakan/splitsmith/issues/934)) ([#1236](https://github.com/mandakan/splitsmith/issues/1236)) ([ceaee79](https://github.com/mandakan/splitsmith/commit/ceaee79f26f41445c3108202933873d9840c40ae))
* **footage:** a re-imported clip is reported as skipped, not added ([#1233](https://github.com/mandakan/splitsmith/issues/1233)) ([#1234](https://github.com/mandakan/splitsmith/issues/1234)) ([f5ea456](https://github.com/mandakan/splitsmith/commit/f5ea456fc1d29d540087df62eacd074b06d9f218))
* **footage:** an import says why each file was skipped ([#1227](https://github.com/mandakan/splitsmith/issues/1227)) ([#1232](https://github.com/mandakan/splitsmith/issues/1232)) ([61cb728](https://github.com/mandakan/splitsmith/commit/61cb728c79c224576a700e0deaef9588d3faf6c7))
* **looks:** long names fit the cards' width, then ellipsize ([#1268](https://github.com/mandakan/splitsmith/issues/1268)) ([#1278](https://github.com/mandakan/splitsmith/issues/1278)) ([9fc4035](https://github.com/mandakan/splitsmith/commit/9fc4035d640bf6bcb35d57d3aafa3660d971661f))


### Performance

* **beep:** run the Hilbert FFT at a fast length ([#1237](https://github.com/mandakan/splitsmith/issues/1237)) ([966437f](https://github.com/mandakan/splitsmith/commit/966437fad16e614e1fa4aea82e03708784a37408))


### Documentation

* **spec:** rendered video first ([#1239](https://github.com/mandakan/splitsmith/issues/1239)) ([cb9ed50](https://github.com/mandakan/splitsmith/commit/cb9ed50cb3895d93d0fa386f57f5b0152b9cbaaf))


### Build / CI

* **deps:** bump fsspec from 2026.4.0 to 2026.6.0 ([#1219](https://github.com/mandakan/splitsmith/issues/1219)) ([e712ebb](https://github.com/mandakan/splitsmith/commit/e712ebbc922641288ed8846c8f7f21d51f655d24))
* **deps:** bump mako from 1.3.12 to 1.4.2 ([#1220](https://github.com/mandakan/splitsmith/issues/1220)) ([5c47706](https://github.com/mandakan/splitsmith/commit/5c477061341a59c7adb67d4fa6617c2b6d55ccb4))
* **deps:** bump urllib3 from 2.7.0 to 2.8.0 ([#1119](https://github.com/mandakan/splitsmith/issues/1119)) ([ad2ad91](https://github.com/mandakan/splitsmith/commit/ad2ad91eebc4dfc77e34aa3a5cee98cb5c9f5065))
* **deps:** bump werkzeug from 3.1.8 to 3.1.9 ([#1221](https://github.com/mandakan/splitsmith/issues/1221)) ([dfb849d](https://github.com/mandakan/splitsmith/commit/dfb849df3eb3f5abb99d53c55bb8a0eb1c891f59))

## [0.60.0](https://github.com/mandakan/splitsmith/compare/v0.59.0...v0.60.0) (2026-10-06)


### Features

* **footage:** the same clip from another path reads as already imported ([#1124](https://github.com/mandakan/splitsmith/issues/1124)) ([#1226](https://github.com/mandakan/splitsmith/issues/1226)) ([295e54d](https://github.com/mandakan/splitsmith/commit/295e54db9935d10f04cefa20a649ce641fae1f49))


### Bug Fixes

* **audit:** a trimmed stage plays even when its proxy is missing ([#1224](https://github.com/mandakan/splitsmith/issues/1224)) ([#1228](https://github.com/mandakan/splitsmith/issues/1228)) ([2cf96f8](https://github.com/mandakan/splitsmith/commit/2cf96f8961c23abd1d667e46c8413b026c8436b7))
* **footage:** the fingerprint backfill runs off the event loop ([#1227](https://github.com/mandakan/splitsmith/issues/1227)) ([#1229](https://github.com/mandakan/splitsmith/issues/1229)) ([a465e83](https://github.com/mandakan/splitsmith/commit/a465e8368775aebee83b56f4f4976cecbb98397f))
* **footage:** two clips with the same file name both import ([#1124](https://github.com/mandakan/splitsmith/issues/1124)) ([#1225](https://github.com/mandakan/splitsmith/issues/1225)) ([a6bcba7](https://github.com/mandakan/splitsmith/commit/a6bcba79411e92d9fc88a949b934c42ed199563f))


### Performance

* **ui:** pages load on first navigation ([#1222](https://github.com/mandakan/splitsmith/issues/1222)) ([7c98dca](https://github.com/mandakan/splitsmith/commit/7c98dcab79aee831880620df3b6db8354a4795b9))

## [0.59.0](https://github.com/mandakan/splitsmith/compare/v0.58.0...v0.59.0) (2026-10-06)


### Features

* **audit:** hosted Audit scrubs the 720p rendition through kind=scrub ([#1217](https://github.com/mandakan/splitsmith/issues/1217)) ([c976a17](https://github.com/mandakan/splitsmith/commit/c976a178a76a0fd25d80d3b2f77b0c1bda0cc09b))
* **audit:** scrub the 720p rendition instead of the 4K trim ([#1208](https://github.com/mandakan/splitsmith/issues/1208)) ([9672571](https://github.com/mandakan/splitsmith/commit/9672571530a17ae594e8713fcdc9d6c3eb1a6e8d))
* **youtube:** explain what connecting a channel allows before the login ([#1218](https://github.com/mandakan/splitsmith/issues/1218)) ([1c37d3a](https://github.com/mandakan/splitsmith/commit/1c37d3addcd039f7fec6c59085bd7eac596ad2e6))


### Bug Fixes

* **take:** find and repair a stage that lists a take's file twice ([#1216](https://github.com/mandakan/splitsmith/issues/1216)) ([be8deb6](https://github.com/mandakan/splitsmith/commit/be8deb6ce7701564ba776a274a30b269383a476c))
* **take:** footage edits act on the clicked stage of a single take ([#1215](https://github.com/mandakan/splitsmith/issues/1215)) ([6ccb2bd](https://github.com/mandakan/splitsmith/commit/6ccb2bd213c1185b01f97aded493a483962f51dd))
* **take:** stream each stage's own clip from a shared single-take source ([#1213](https://github.com/mandakan/splitsmith/issues/1213)) ([77bf328](https://github.com/mandakan/splitsmith/commit/77bf328b6b80d945979606199aeb833d5df28593))

## [0.58.0](https://github.com/mandakan/splitsmith/compare/v0.57.0...v0.58.0) (2026-10-05)


### Features

* **export:** print the shooter's division on the title page ([#1206](https://github.com/mandakan/splitsmith/issues/1206)) ([b1028c5](https://github.com/mandakan/splitsmith/commit/b1028c57484c36befc6d5acefef36c81b55b1f10))


### Bug Fixes

* **audit:** a trim re-cut no longer leaves the player stuck on "Buffering..." ([#1196](https://github.com/mandakan/splitsmith/issues/1196)) ([825fcfc](https://github.com/mandakan/splitsmith/commit/825fcfc048d9c3d97425949a72fbb48fd8f58843))
* **hosted:** name, stop and guard the pooled database connections ([#1204](https://github.com/mandakan/splitsmith/issues/1204)) ([1746480](https://github.com/mandakan/splitsmith/commit/1746480c6401244cf75c3ff91df6228fbeeace6d))
* **spa:** count the progress strip's batch, not the poll list ([#1203](https://github.com/mandakan/splitsmith/issues/1203)) ([52a4cae](https://github.com/mandakan/splitsmith/commit/52a4cae6eee26131373fc1478ad64261fd7b5421))


### Performance

* **hosted:** keep the queue deferrer's pool open per long-lived loop ([#1205](https://github.com/mandakan/splitsmith/issues/1205)) ([7f38295](https://github.com/mandakan/splitsmith/commit/7f38295103c8c95182e86da1f8e3eea6642d844c))


### Documentation

* **hosted:** serve on the Neon pooler, the worker direct, statement cache on ([#1207](https://github.com/mandakan/splitsmith/issues/1207)) ([b8adec2](https://github.com/mandakan/splitsmith/commit/b8adec254479a800c57726134c898d14f13c3ec8))

## [0.57.0](https://github.com/mandakan/splitsmith/compare/v0.56.0...v0.57.0) (2026-10-04)


### Features

* **hosted:** pooled database connections per event loop ([#1184](https://github.com/mandakan/splitsmith/issues/1184)) ([4c4f071](https://github.com/mandakan/splitsmith/commit/4c4f0719540a309f2fcb2c6404f38b9262596678))


### Performance

* **hosted:** answer source and trim presence from one listing per prefix ([#1186](https://github.com/mandakan/splitsmith/issues/1186)) ([e224250](https://github.com/mandakan/splitsmith/commit/e224250744b8102fb13ec5edeb598bea1192f79f))
* **hosted:** load the picker's detail for every match in two queries ([#1187](https://github.com/mandakan/splitsmith/issues/1187)) ([38e1f23](https://github.com/mandakan/splitsmith/commit/38e1f23bbd2ee7facb6667c96fa74cf311361f14))
* **hosted:** the jobs poll carries active jobs and failures, not the account's history ([#1189](https://github.com/mandakan/splitsmith/issues/1189)) ([8ae03f1](https://github.com/mandakan/splitsmith/commit/8ae03f1aae20729cbc4df177a8bfb0db459e0164))
* **hosted:** triage and beep-queue load the match once; the SPA fetches each once per open ([#1188](https://github.com/mandakan/splitsmith/issues/1188)) ([0bfc91c](https://github.com/mandakan/splitsmith/commit/0bfc91c58332895b3c4e8b39793df391b3e1708a))

## [0.56.0](https://github.com/mandakan/splitsmith/compare/v0.55.0...v0.56.0) (2026-10-03)


### Features

* **site:** the waitlist form files an access request ([#1175](https://github.com/mandakan/splitsmith/issues/1175)) ([9d7bde6](https://github.com/mandakan/splitsmith/commit/9d7bde6bf1fa0c049cfab9157c9aca35ff5d1792))


### Bug Fixes

* **serve:** mask the database password in the startup line ([#1174](https://github.com/mandakan/splitsmith/issues/1174)) ([677e001](https://github.com/mandakan/splitsmith/commit/677e0014e6efb27f8fe4da291a9889ca7d9c645c))

## [0.55.0](https://github.com/mandakan/splitsmith/compare/v0.54.0...v0.55.0) (2026-10-03)


### Features

* **hosted:** account access tiers and access requests ([#1173](https://github.com/mandakan/splitsmith/issues/1173)) ([12c9eb0](https://github.com/mandakan/splitsmith/commit/12c9eb030e788207cf8068c40557c2effe349c79))


### Bug Fixes

* **ci:** the tagged Linux desktop build uses Python 3.12, not the container's 3.10 ([#1167](https://github.com/mandakan/splitsmith/issues/1167)) ([300f7c6](https://github.com/mandakan/splitsmith/commit/300f7c687017f27f264235ba305cc303f5549a85))
* **export:** a first export starts on the YouTube video, with its cards ([#1171](https://github.com/mandakan/splitsmith/issues/1171)) ([8a00ee9](https://github.com/mandakan/splitsmith/commit/8a00ee9dfccfad1fd166b0358a689cb4762a1535))
* **hosted:** scope filesystem and render work to each account ([#1172](https://github.com/mandakan/splitsmith/issues/1172)) ([ad52d2f](https://github.com/mandakan/splitsmith/commit/ad52d2f2540231165d6cf37f8d64c1ede414f905))


### Documentation

* **site:** install instructions for the macOS and Linux desktop apps ([#1169](https://github.com/mandakan/splitsmith/issues/1169)) ([5714dfd](https://github.com/mandakan/splitsmith/commit/5714dfd5ac37c4ae521724e14945740597e1a9b5))


### Build / CI

* docs and marketing-site changes skip CI, the edge image and the staging deploy ([#1170](https://github.com/mandakan/splitsmith/issues/1170)) ([3e97bf5](https://github.com/mandakan/splitsmith/commit/3e97bf50dda55a2d6d8a4506cf3dd7f1bcfb5321))

## [0.54.0](https://github.com/mandakan/splitsmith/compare/v0.53.0...v0.54.0) (2026-10-03)


### Features

* **desktop:** Linux AppImage and .deb ([#1161](https://github.com/mandakan/splitsmith/issues/1161)) ([b2ad3f0](https://github.com/mandakan/splitsmith/commit/b2ad3f08240f0d86da4fbcd2115bf147ee91b8e6))


### Bug Fixes

* **desktop:** every shipped app bundles the wheel with the baked YouTube client ([#1164](https://github.com/mandakan/splitsmith/issues/1164)) ([2c72b7c](https://github.com/mandakan/splitsmith/commit/2c72b7c8d1cbe27b2981f23e86cd34e8aa156ffb))
* **sync:** ask again when a sync ends without a command's result ([#1165](https://github.com/mandakan/splitsmith/issues/1165)) ([c7370f8](https://github.com/mandakan/splitsmith/commit/c7370f8775b9a166f61d3348385d99c1ac3d7201))


### Build / CI

* **image:** layer cache in GHCR; a cache failure falls back to a cold build ([#1166](https://github.com/mandakan/splitsmith/issues/1166)) ([e2dbeeb](https://github.com/mandakan/splitsmith/commit/e2dbeeb058ca84719b25b6c0a882eab4b3dd9190))

## [0.53.0](https://github.com/mandakan/splitsmith/compare/v0.52.0...v0.53.0) (2026-10-02)


### Features

* **export:** a live race in the grid's free square ([#1160](https://github.com/mandakan/splitsmith/issues/1160)) ([57ef105](https://github.com/mandakan/splitsmith/commit/57ef1056879763764de93ee066ec01b57c77364b))
* **export:** a main camera and one inset, replacing rotating corners ([#1157](https://github.com/mandakan/splitsmith/issues/1157)) ([16d3a39](https://github.com/mandakan/splitsmith/commit/16d3a39ea6a6c30e25bdab90b90f6a182355aebe))
* **export:** the compare grid publishes to YouTube like one shooter's render ([#1154](https://github.com/mandakan/splitsmith/issues/1154)) ([b603ae4](https://github.com/mandakan/splitsmith/commit/b603ae45ecc3f2b5773cd27ed34503a81ae209fd))
* **export:** the grid's free square shows the stage, its splits or the match ([#1159](https://github.com/mandakan/splitsmith/issues/1159)) ([5373ef7](https://github.com/mandakan/splitsmith/commit/5373ef701ae3e9f64a3bc8fde17fd52e1c6b26c1))
* **export:** the grid's tiles get the main camera and inset too ([#1158](https://github.com/mandakan/splitsmith/issues/1158)) ([dd25139](https://github.com/mandakan/splitsmith/commit/dd251398f36d27a90b9af6055b08e126d902448e))
* **share:** each share link can open on its own cameras ([#1152](https://github.com/mandakan/splitsmith/issues/1152)) ([0400871](https://github.com/mandakan/splitsmith/commit/040087122ddd18047b11c5b6c50ea35e36351fbf))

## [0.52.0](https://github.com/mandakan/splitsmith/compare/v0.51.0...v0.52.0) (2026-10-02)


### Features

* **compare, splits, share:** cameras hold across stages; starting cameras set from the share dialog ([#1150](https://github.com/mandakan/splitsmith/issues/1150)) ([a3ebcc3](https://github.com/mandakan/splitsmith/commit/a3ebcc3e60068d586dc6b1a09308b5d78a758ba8))

## [0.51.0](https://github.com/mandakan/splitsmith/compare/v0.50.0...v0.51.0) (2026-10-02)


### Features

* **compare:** camera picker in the tile header, foldable shot lanes, cinema mode ([#1148](https://github.com/mandakan/splitsmith/issues/1148)) ([079402d](https://github.com/mandakan/splitsmith/commit/079402d6c4a59ad784712f6535e81bed5683d405))

## [0.50.0](https://github.com/mandakan/splitsmith/compare/v0.49.1...v0.50.0) (2026-10-02)


### Features

* **compare:** every camera angle shown on the tile, named, with a hover preview ([#1145](https://github.com/mandakan/splitsmith/issues/1145)) ([bb3f3a9](https://github.com/mandakan/splitsmith/commit/bb3f3a9b68d1ed5d74da38547ddc9cfd3196ffab))
* **compare:** hear every shooter in a mix; mute, unmute and solo ([#1147](https://github.com/mandakan/splitsmith/issues/1147)) ([49de9b4](https://github.com/mandakan/splitsmith/commit/49de9b4b60dd4a5ee2b9dab068b0cf2cdafef638))
* **splits:** every shooter on every stage, sorted per stage, best marked ([#1146](https://github.com/mandakan/splitsmith/issues/1146)) ([deaf027](https://github.com/mandakan/splitsmith/commit/deaf027f26cb8c667c4935aed653e46b21ed8445))


### Documentation

* **site:** the footage sort is about videos from one or more sources ([#1143](https://github.com/mandakan/splitsmith/issues/1143)) ([fbdab95](https://github.com/mandakan/splitsmith/commit/fbdab9585923641956f5573bba267f937fc1caf4))

## [0.49.1](https://github.com/mandakan/splitsmith/compare/v0.49.0...v0.49.1) (2026-10-02)


### Bug Fixes

* **compare:** Play all with every shooter showing plays the stages side by side ([#1140](https://github.com/mandakan/splitsmith/issues/1140)) ([d91bec7](https://github.com/mandakan/splitsmith/commit/d91bec7b1567d81a76b4f202fadfefcfb27bffab))


### Documentation

* Add footage is the footage sort; the beep queue (README and site) ([#1141](https://github.com/mandakan/splitsmith/issues/1141)) ([d808048](https://github.com/mandakan/splitsmith/commit/d8080487785bf9c09b4019a9eed98a1d65a0edff))

## [0.49.0](https://github.com/mandakan/splitsmith/compare/v0.48.1...v0.49.0) (2026-10-02)


### Features

* **audit:** a beep review queue, one unconfirmed beep after the other ([#1138](https://github.com/mandakan/splitsmith/issues/1138)) ([4c2d301](https://github.com/mandakan/splitsmith/commit/4c2d301849a15ad5b2c08424ae2cec8a61cbce39))
* **footage:** beep state per file on the chips; no beep times in the coverage table ([#1137](https://github.com/mandakan/splitsmith/issues/1137)) ([bf33d23](https://github.com/mandakan/splitsmith/commit/bf33d23ecec94669303f5b037bbe30080b258b0c))

## [0.48.1](https://github.com/mandakan/splitsmith/compare/v0.48.0...v0.48.1) (2026-10-02)


### Bug Fixes

* **audit:** play iPhone .MOV in the beep picker; no Confirm beep while detection runs ([#1136](https://github.com/mandakan/splitsmith/issues/1136)) ([40d4c2b](https://github.com/mandakan/splitsmith/commit/40d4c2b4b4f88c55820566a2e99700fe583b5cab))
* **footage-sort:** keep a sort open while clips still need the user ([#1133](https://github.com/mandakan/splitsmith/issues/1133)) ([d948098](https://github.com/mandakan/splitsmith/commit/d948098c65192d26c9cda86ef2064406f598045c))
* **footage-sort:** show the role the import will give, never a primary it will not make ([#1135](https://github.com/mandakan/splitsmith/issues/1135)) ([988cd85](https://github.com/mandakan/splitsmith/commit/988cd85598671e10d3e80992efd9b0709358f951))

## [0.48.0](https://github.com/mandakan/splitsmith/compare/v0.47.0...v0.48.0) (2026-10-02)


### Features

* **footage-sort:** import one shooter at a time; select all per shooter ([#1130](https://github.com/mandakan/splitsmith/issues/1130)) ([167787f](https://github.com/mandakan/splitsmith/commit/167787f896f35505aaf523d0836f7ed67c305ff2))
* **footage:** Add footage is the footage sort; open sorts can be continued ([#1132](https://github.com/mandakan/splitsmith/issues/1132)) ([1e145d2](https://github.com/mandakan/splitsmith/commit/1e145d2eaae2a43d2a79b59e2487ed10f77c6e95))

## [0.47.0](https://github.com/mandakan/splitsmith/compare/v0.46.1...v0.47.0) (2026-10-02)


### Features

* **footage-sort:** hover-scrub thumbnails and a player that steps through the clips ([#1128](https://github.com/mandakan/splitsmith/issues/1128)) ([af458cd](https://github.com/mandakan/splitsmith/commit/af458cdf35468e9b208e02ce0fa25953b6e3e1b5))

## [0.46.1](https://github.com/mandakan/splitsmith/compare/v0.46.0...v0.46.1) (2026-10-02)


### Bug Fixes

* **footage-sort:** Sort across shooters sorts without a picker; the picker takes a parent folder ([#1127](https://github.com/mandakan/splitsmith/issues/1127)) ([d8a2575](https://github.com/mandakan/splitsmith/commit/d8a257552d4d83edd5da589bd9304b5dd9334097))
* **footage-sort:** sort footage first added to the wrong shooter ([#1125](https://github.com/mandakan/splitsmith/issues/1125)) ([86cc475](https://github.com/mandakan/splitsmith/commit/86cc475792d631d69015d54c4d47f933448d9da2))

## [0.46.0](https://github.com/mandakan/splitsmith/compare/v0.45.1...v0.46.0) (2026-10-01)


### Features

* sort a shared footage folder across shooters (local mode) ([#1120](https://github.com/mandakan/splitsmith/issues/1120)) ([739639b](https://github.com/mandakan/splitsmith/commit/739639bee002dfd984562a082e7bba43900662be))
* **sync:** render and upload to YouTube on the desktop from the phone ([#1113](https://github.com/mandakan/splitsmith/issues/1113)) ([b261118](https://github.com/mandakan/splitsmith/commit/b26111810f1c7f6b9c781d0266558ed2c388d828))


### Bug Fixes

* **ingest:** match clips by the camera's recording time, several cameras per run ([#1118](https://github.com/mandakan/splitsmith/issues/1118)) ([70ffe76](https://github.com/mandakan/splitsmith/commit/70ffe76dd7625d6d2f89e05892627a0c925d2a9e))

## [0.45.1](https://github.com/mandakan/splitsmith/compare/v0.45.0...v0.45.1) (2026-09-28)


### Bug Fixes

* **sync:** a command's outcome survives a failed completion call; e2e test fits CI ([#1111](https://github.com/mandakan/splitsmith/issues/1111)) ([f5860c2](https://github.com/mandakan/splitsmith/commit/f5860c2280b2a77488ca2d6191021ef67bf4887c))

## [0.45.0](https://github.com/mandakan/splitsmith/compare/v0.44.0...v0.45.0) (2026-09-28)


### Features

* **sync:** the desktop runs commands the phone queues ([#1104](https://github.com/mandakan/splitsmith/issues/1104)) ([#1109](https://github.com/mandakan/splitsmith/issues/1109)) ([5910c40](https://github.com/mandakan/splitsmith/commit/5910c40f61fba7755e3802d23853bfca6d7ee1f8))
* **sync:** the hosted desktop command queue ([#1103](https://github.com/mandakan/splitsmith/issues/1103)) ([#1108](https://github.com/mandakan/splitsmith/issues/1108)) ([9cebd5f](https://github.com/mandakan/splitsmith/commit/9cebd5fd032f41054ebf7fed43162f8735233351))
* **ui:** ask the desktop to re-detect a stage from the phone ([#1105](https://github.com/mandakan/splitsmith/issues/1105)) ([#1110](https://github.com/mandakan/splitsmith/issues/1110)) ([3c75c6c](https://github.com/mandakan/splitsmith/commit/3c75c6c2fc8b38972f27060a1c480475202dba67))


### Documentation

* **spec:** desktop command queue (auto-sync v2) ([#1106](https://github.com/mandakan/splitsmith/issues/1106)) ([9653297](https://github.com/mandakan/splitsmith/commit/96532979c361abe2dcdc039d7d890459f6b35020))

## [0.44.0](https://github.com/mandakan/splitsmith/compare/v0.43.1...v0.44.0) (2026-09-28)


### Features

* **desktop:** one-command signed release; feed waits for the DMG ([#1098](https://github.com/mandakan/splitsmith/issues/1098)) ([cd24797](https://github.com/mandakan/splitsmith/commit/cd247976b843a2d7f017d814fa8b5de37817149e))
* **ui:** delete a match from its Matches row; say which copy is deleted ([#1102](https://github.com/mandakan/splitsmith/issues/1102)) ([d85332a](https://github.com/mandakan/splitsmith/commit/d85332a4d2413f0a49bc1cc721cc111fe8af8a03))


### Documentation

* auto-sync follow-up invariants, local verification safety, release practice ([#1101](https://github.com/mandakan/splitsmith/issues/1101)) ([99c05fe](https://github.com/mandakan/splitsmith/commit/99c05fe32337e68d4e3219a396ecef7bdc43e070))

## [0.43.1](https://github.com/mandakan/splitsmith/compare/v0.43.0...v0.43.1) (2026-09-27)


### Bug Fixes

* **audit:** follow the current shot without scrolling the page ([#1067](https://github.com/mandakan/splitsmith/issues/1067)) ([#1083](https://github.com/mandakan/splitsmith/issues/1083)) ([2d206da](https://github.com/mandakan/splitsmith/commit/2d206da204a32e6fd94543c504afa252a338d53f))
* **sync:** a failed auto-sync waits for a change instead of retrying ([#1070](https://github.com/mandakan/splitsmith/issues/1070)) ([#1087](https://github.com/mandakan/splitsmith/issues/1087)) ([72d4a65](https://github.com/mandakan/splitsmith/commit/72d4a65dffacb70c12c1c1e74f4d367da019d365))
* **sync:** auto-sync falls back to manifests on a hosted without /fingerprints ([#1071](https://github.com/mandakan/splitsmith/issues/1071)) ([#1090](https://github.com/mandakan/splitsmith/issues/1090)) ([d1ba851](https://github.com/mandakan/splitsmith/commit/d1ba851b589c299a6447d1ffd4701cec7fc3773e))
* **sync:** every local audit writer holds audit_lock ([#1075](https://github.com/mandakan/splitsmith/issues/1075)) ([#1094](https://github.com/mandakan/splitsmith/issues/1094)) ([f64e9a7](https://github.com/mandakan/splitsmith/commit/f64e9a7eca949b3c362ab00fff3930665e6512e1))
* **sync:** hold automatic syncs while a render runs on any match ([#1082](https://github.com/mandakan/splitsmith/issues/1082)) ([9426d90](https://github.com/mandakan/splitsmith/commit/9426d909845297fe91da0cc8872c730887f93d81))
* **sync:** one auto-sync per machine, one sync per match across processes ([#1076](https://github.com/mandakan/splitsmith/issues/1076)) ([#1095](https://github.com/mandakan/splitsmith/issues/1095)) ([8f6c052](https://github.com/mandakan/splitsmith/commit/8f6c052c9401104a69b664f29fe4f905bc8c051b))
* **sync:** remove a stale web rendition after a re-trim whose transcode failed ([#1077](https://github.com/mandakan/splitsmith/issues/1077)) ([#1096](https://github.com/mandakan/splitsmith/issues/1096)) ([881a5b3](https://github.com/mandakan/splitsmith/commit/881a5b3355dac25c242649598dcd769a9c7cb62b))
* **sync:** retry a failed reconcile step when any of its inputs change ([#1069](https://github.com/mandakan/splitsmith/issues/1069)) ([#1086](https://github.com/mandakan/splitsmith/issues/1086)) ([8e56005](https://github.com/mandakan/splitsmith/commit/8e56005406b0f03d19f7614b5933fc9bdc27b55c))
* **sync:** stop on a match deleted on hosted instead of recreating it ([#1088](https://github.com/mandakan/splitsmith/issues/1088)) ([061dbcb](https://github.com/mandakan/splitsmith/commit/061dbcb5446bad0221968707f8773a6212446ed0))
* **sync:** the auto-sync fingerprint catches a delete plus insert at equal versions ([#1072](https://github.com/mandakan/splitsmith/issues/1072)) ([#1091](https://github.com/mandakan/splitsmith/issues/1091)) ([0162111](https://github.com/mandakan/splitsmith/commit/016211180c1f187338f1d1623d5d102acd5014d9))
* **sync:** the SyncCard no longer says "0 files changed" when only docs changed ([#1074](https://github.com/mandakan/splitsmith/issues/1074)) ([#1093](https://github.com/mandakan/splitsmith/issues/1093)) ([cefb69e](https://github.com/mandakan/splitsmith/commit/cefb69ecf02481d1122c93e82c0fa59dde746f15))
* **ui:** a web-only mirror on non-presigned storage streams its rendition ([#1078](https://github.com/mandakan/splitsmith/issues/1078)) ([#1097](https://github.com/mandakan/splitsmith/issues/1097)) ([18dfb0f](https://github.com/mandakan/splitsmith/commit/18dfb0f4d1ae9d0673c2f9b77797b8e2d37b5634))
* **ui:** name the match on match-wide jobs instead of "(no target)" ([#1089](https://github.com/mandakan/splitsmith/issues/1089)) ([f53c54e](https://github.com/mandakan/splitsmith/commit/f53c54e213bb6256d23fa3c3388e63e461129d7d))


### Performance

* **export:** cache rendered MP4 segments; report each render step ([#1085](https://github.com/mandakan/splitsmith/issues/1085)) ([ebdaef2](https://github.com/mandakan/splitsmith/commit/ebdaef2744b710d90ac0839e9df1673426ed3e4c))

## [0.43.0](https://github.com/mandakan/splitsmith/compare/v0.42.0...v0.43.0) (2026-09-27)


### Features

* **sync:** desktop auto-sync and the pipeline reconciler ([#1068](https://github.com/mandakan/splitsmith/issues/1068)) ([e7be9d7](https://github.com/mandakan/splitsmith/commit/e7be9d77f82afcb4f0921b54803622258693a027))
* **sync:** web-only mirror media (auto-sync v1.1) ([#1079](https://github.com/mandakan/splitsmith/issues/1079)) ([cee7d23](https://github.com/mandakan/splitsmith/commit/cee7d2392c9936bff7574c6508909677b04124f2))


### Bug Fixes

* **export:** forward every export option from the SPA; name unnamed stages ([#1080](https://github.com/mandakan/splitsmith/issues/1080)) ([7ccc86f](https://github.com/mandakan/splitsmith/commit/7ccc86f0345b1860b5c90f0ac22ad48509b4f1c1))

## [0.42.0](https://github.com/mandakan/splitsmith/compare/v0.41.0...v0.42.0) (2026-09-27)


### Features

* **beep-review:** touch picker for mobile beep review on the mirror ([#1064](https://github.com/mandakan/splitsmith/issues/1064)) ([97bb4fb](https://github.com/mandakan/splitsmith/commit/97bb4fb586cd10ea8faaa59baec6866e6a9de417))
* **ensemble:** held-out voter C baseline, grouped by stage and by match ([#1045](https://github.com/mandakan/splitsmith/issues/1045)) ([#1062](https://github.com/mandakan/splitsmith/issues/1062)) ([963d217](https://github.com/mandakan/splitsmith/commit/963d217e08f44a66e416d6f27c955598fb79aa2b))


### Bug Fixes

* **docker:** bump ffmpeg pin to autobuild-2026-09-26-13-03 ([#1065](https://github.com/mandakan/splitsmith/issues/1065)) ([0ceee80](https://github.com/mandakan/splitsmith/commit/0ceee80771c9807b835cc9f763d8634adb21ce93))
* **docker:** serve ffmpeg from our own mirror release ([#1066](https://github.com/mandakan/splitsmith/issues/1066)) ([cfed65a](https://github.com/mandakan/splitsmith/commit/cfed65add8bf24540fad1d1062c2a34114698288))

## [0.41.0](https://github.com/mandakan/splitsmith/compare/v0.40.1...v0.41.0) (2026-09-22)


### Features

* **desktop:** Electron packaging for macOS (arm64 DMG) ([#1059](https://github.com/mandakan/splitsmith/issues/1059)) ([5712fe4](https://github.com/mandakan/splitsmith/commit/5712fe4cedad37d8d3b91c1774dcbaa995cf6ebe))
* **youtube:** hosted upload ([#1000](https://github.com/mandakan/splitsmith/issues/1000) phase 2) ([#1057](https://github.com/mandakan/splitsmith/issues/1057)) ([13a0754](https://github.com/mandakan/splitsmith/commit/13a07543b0c1484cde5a44bdbef2497b5cb6a42a))


### Bug Fixes

* four small data-safety bugs ([#931](https://github.com/mandakan/splitsmith/issues/931), [#933](https://github.com/mandakan/splitsmith/issues/933), [#930](https://github.com/mandakan/splitsmith/issues/930), [#1033](https://github.com/mandakan/splitsmith/issues/1033)) ([#1060](https://github.com/mandakan/splitsmith/issues/1060)) ([acface9](https://github.com/mandakan/splitsmith/commit/acface9b3cadb8efe829353cb1255003e02707ed))
* **match:** read per-shooter data from project.json, not the merge-time snapshot ([#953](https://github.com/mandakan/splitsmith/issues/953)) ([#1061](https://github.com/mandakan/splitsmith/issues/1061)) ([0020d92](https://github.com/mandakan/splitsmith/commit/0020d922fd2b52eefc62d38baac1115cb3b8586e))


### Documentation

* **workers:** WSL2 SSH recipe; agent auto-update script and timer ([#1031](https://github.com/mandakan/splitsmith/issues/1031)) ([d13fa3f](https://github.com/mandakan/splitsmith/commit/d13fa3f72e5249c68e2d42110b6b8735db15fe66))

## [0.40.1](https://github.com/mandakan/splitsmith/compare/v0.40.0...v0.40.1) (2026-09-18)


### Documentation

* **site:** privacy policy states how YouTube data is protected ([#1043](https://github.com/mandakan/splitsmith/issues/1043)) ([3f1b9ad](https://github.com/mandakan/splitsmith/commit/3f1b9ad5c4cb1139c1ebbda03405248edb0592a6))
* **youtube:** record that Google verification and the API audit passed ([#1054](https://github.com/mandakan/splitsmith/issues/1054)) ([e58994e](https://github.com/mandakan/splitsmith/commit/e58994ef0d737c0b94bf1c62bf9c85e385929227))

## [0.40.0](https://github.com/mandakan/splitsmith/compare/v0.39.0...v0.40.0) (2026-09-15)


### Features

* **export:** Look gallery with generic thumbnails ([#1040](https://github.com/mandakan/splitsmith/issues/1040)) ([f15c459](https://github.com/mandakan/splitsmith/commit/f15c4595ba70c5eadd5548199b42aa66c57b6e4b))
* **export:** presets, last-used and option groups ([#1038](https://github.com/mandakan/splitsmith/issues/1038)) ([d4cef20](https://github.com/mandakan/splitsmith/commit/d4cef20d18ac23fdc7a47a530ffbf8d505d93834))
* **export:** real-match preview in the rail ([#1041](https://github.com/mandakan/splitsmith/issues/1041)) ([30027d4](https://github.com/mandakan/splitsmith/commit/30027d4321711c749c1d6405267979fdfb5bd279))


### Documentation

* export screenshots and copy for presets, the gallery and the preview ([#1042](https://github.com/mandakan/splitsmith/issues/1042)) ([dc4081e](https://github.com/mandakan/splitsmith/commit/dc4081e04cc9fdcaa91b685caa5bafb76b64a8c2))

## [0.39.0](https://github.com/mandakan/splitsmith/compare/v0.38.1...v0.39.0) (2026-09-15)


### Features

* **playback:** 720p faststart web rendition of each trim for hosted streaming ([#1037](https://github.com/mandakan/splitsmith/issues/1037)) ([2914a49](https://github.com/mandakan/splitsmith/commit/2914a4952c3075fd271f841dbc94152428bd05f0))


### Documentation

* **oauth:** 1000-character short form of the scope justification ([#1035](https://github.com/mandakan/splitsmith/issues/1035)) ([5624f63](https://github.com/mandakan/splitsmith/commit/5624f63bb1faf8dba6b717af036b20a8a61d0c3a))
* **oauth:** scope justification argues minimum scopes explicitly ([#1034](https://github.com/mandakan/splitsmith/issues/1034)) ([879e3c6](https://github.com/mandakan/splitsmith/commit/879e3c64eb2269f1f9508994ad77c726729f7774))

## [0.38.1](https://github.com/mandakan/splitsmith/compare/v0.38.0...v0.38.1) (2026-09-15)


### Bug Fixes

* **ui:** Workers admin page on the visual budget, with a way back ([#1030](https://github.com/mandakan/splitsmith/issues/1030)) ([d380d97](https://github.com/mandakan/splitsmith/commit/d380d97b92328470a5e4b8a21ac0431cb17de39d))

## [0.38.0](https://github.com/mandakan/splitsmith/compare/v0.37.1...v0.38.0) (2026-09-15)


### Features

* **export:** export a stage from its beep and stage time, without audited shots ([#1026](https://github.com/mandakan/splitsmith/issues/1026)) ([a40eec6](https://github.com/mandakan/splitsmith/commit/a40eec6f45e3fecf8c998c696433364e2ba11f7e))
* **export:** per-option hints for stages without splits; scoring-only summary pinned ([#1028](https://github.com/mandakan/splitsmith/issues/1028)) ([9ad90ee](https://github.com/mandakan/splitsmith/commit/9ad90ee8fae05b3584f134a5ccc697c5cdf17fd0))


### Bug Fixes

* **ui:** Export page polish: YouTube block layout, rail pinned under the shell header ([#1027](https://github.com/mandakan/splitsmith/issues/1027)) ([298a650](https://github.com/mandakan/splitsmith/commit/298a6508eb95cf954b1d21c790b22b7e31b89de2))

## [0.37.1](https://github.com/mandakan/splitsmith/compare/v0.37.0...v0.37.1) (2026-09-15)


### Bug Fixes

* **build:** release-please keeps uv.lock's version in step with pyproject ([#1023](https://github.com/mandakan/splitsmith/issues/1023)) ([49f7447](https://github.com/mandakan/splitsmith/commit/49f74476aa41e2fbd7784e2149b1b87c8f8037b3))
* **build:** uv.lock updater filters on the tagged value release-please's TOML parser produces ([#1025](https://github.com/mandakan/splitsmith/issues/1025)) ([f229e10](https://github.com/mandakan/splitsmith/commit/f229e10458e0046e8e6270adea45b1c892027207))

## [0.37.0](https://github.com/mandakan/splitsmith/compare/v0.36.0...v0.37.0) (2026-09-15)


### Features

* **youtube:** playlist picker over the channel's playlists, upload by playlist id ([#1021](https://github.com/mandakan/splitsmith/issues/1021)) ([ada94b0](https://github.com/mandakan/splitsmith/commit/ada94b00cef69194c48692c98547d68d8fd63958))
* **youtube:** playlist, scheduled publish and subscriber notification on upload ([#1019](https://github.com/mandakan/splitsmith/issues/1019)) ([5790703](https://github.com/mandakan/splitsmith/commit/579070310f43f8a13955c2ebc46550e143e936bb))

## [0.36.0](https://github.com/mandakan/splitsmith/compare/v0.35.0...v0.36.0) (2026-09-15)


### Features

* **scoreboard:** anonymous v1 reads, bearer only when configured, User-Agent splitsmith/&lt;version&gt; ([#1018](https://github.com/mandakan/splitsmith/issues/1018)) ([710207b](https://github.com/mandakan/splitsmith/commit/710207bb8b280cb4c2ec7fcf0ead8b71bc515795))
* **ui:** connect YouTube and upload renders from the Export page, phase 1 PR B of [#1000](https://github.com/mandakan/splitsmith/issues/1000) ([#1014](https://github.com/mandakan/splitsmith/issues/1014)) ([ffa4c51](https://github.com/mandakan/splitsmith/commit/ffa4c5130e3736e16bfd13c72e6f7c0997611850))
* **ui:** create-match opens on the scoreboard variant, manual is the fallback ([#1017](https://github.com/mandakan/splitsmith/issues/1017)) ([ada7c42](https://github.com/mandakan/splitsmith/commit/ada7c42900a5b3b438599065198c23a9bd6c85d4))
* **youtube:** direct upload from the CLI, phase 1 of [#1000](https://github.com/mandakan/splitsmith/issues/1000) ([#1012](https://github.com/mandakan/splitsmith/issues/1012)) ([05375d5](https://github.com/mandakan/splitsmith/commit/05375d5ec6d2fe6b097f0f69c992869eda7839e4))


### Build / CI

* bake the YouTube OAuth client into the wheel at publish ([#1015](https://github.com/mandakan/splitsmith/issues/1015)) ([e2de09c](https://github.com/mandakan/splitsmith/commit/e2de09c7d19e423424f43f8ea0fcae2285ae09ef))

## [0.35.0](https://github.com/mandakan/splitsmith/compare/v0.34.0...v0.35.0) (2026-09-14)


### Features

* **api:** generated-card fields on the compare-grid export request ([#973](https://github.com/mandakan/splitsmith/issues/973)) ([#984](https://github.com/mandakan/splitsmith/issues/984)) ([9c2a1e8](https://github.com/mandakan/splitsmith/commit/9c2a1e87b6da0d624bd87caecb3a1c412751be15))
* **api:** overlay, theme and summary hold on the compare-grid export request ([#705](https://github.com/mandakan/splitsmith/issues/705), endpoint half) ([#990](https://github.com/mandakan/splitsmith/issues/990)) ([ac9d1f0](https://github.com/mandakan/splitsmith/commit/ac9d1f00e166f2ee297f3070993580ee63bb03f7))
* **cli:** match export --youtube-sidecar, moved with a renamed output ([#992](https://github.com/mandakan/splitsmith/issues/992)) ([63cc71d](https://github.com/mandakan/splitsmith/commit/63cc71d49dfcb074c45dc9484bf75e70ee169fdf))
* **coach:** split &lt;= 1.0 s, transition &lt;= 2.0 s, thresholds from config, match reclassify verb ([#995](https://github.com/mandakan/splitsmith/issues/995)) ([019860e](https://github.com/mandakan/splitsmith/commit/019860e0654b6f2cb57db480330de96fc829dac9))
* **compare:** generated title page, stage cards and closing card on the grid MP4 ([#973](https://github.com/mandakan/splitsmith/issues/973), part 2) ([#977](https://github.com/mandakan/splitsmith/issues/977)) ([888003e](https://github.com/mandakan/splitsmith/commit/888003eb10bb9c77dc8c28c379f43023326303d6))
* **export:** --description-lead opens the YouTube sidecar's description ([#1006](https://github.com/mandakan/splitsmith/issues/1006)) ([2ee681b](https://github.com/mandakan/splitsmith/commit/2ee681b7dc33eee0599cf138a672d6ed401b5c30))
* **export:** generated title page, stage cards and intro/outro in the rendered MP4 ([#973](https://github.com/mandakan/splitsmith/issues/973), part 1) ([#975](https://github.com/mandakan/splitsmith/issues/975)) ([5481093](https://github.com/mandakan/splitsmith/commit/54810935ef71dbd76ba9cda5d9ca8036b2099554))
* **export:** paste-ready YouTube text and a thumbnail beside the sidecar ([#1007](https://github.com/mandakan/splitsmith/issues/1007)) ([78641a3](https://github.com/mandakan/splitsmith/commit/78641a30bae1d130aeddeb30297fe5cf49440b11))
* **export:** per-stage summary card (PNG + held ProRes MOV) beside the overlay MOV ([#972](https://github.com/mandakan/splitsmith/issues/972)) ([#980](https://github.com/mandakan/splitsmith/issues/980)) ([1d6c5f0](https://github.com/mandakan/splitsmith/commit/1d6c5f05d36a704e83124ee9e31886e6e7ab5bfa))
* **export:** stage summary held after each stage in the rendered MP4 ([#972](https://github.com/mandakan/splitsmith/issues/972)) ([#979](https://github.com/mandakan/splitsmith/issues/979)) ([31906f1](https://github.com/mandakan/splitsmith/commit/31906f122f238c384e7ab9347cebe3dc71e6877c))
* **hosted:** the compare grid renders, pushes and downloads on a hosted install ([#755](https://github.com/mandakan/splitsmith/issues/755)) ([#993](https://github.com/mandakan/splitsmith/issues/993)) ([cacd04f](https://github.com/mandakan/splitsmith/commit/cacd04f341c8194304434a50742068b40423949d))
* **mp4:** --youtube-sidecar embeds chapter atoms in the rendered MP4 ([#204](https://github.com/mandakan/splitsmith/issues/204) follow-up) ([#1004](https://github.com/mandakan/splitsmith/issues/1004)) ([dd5a6cb](https://github.com/mandakan/splitsmith/commit/dd5a6cb4881334dfac29a290451264c7408d3f18))
* **site:** redo splitsmith.app on the restructured UI ([#1009](https://github.com/mandakan/splitsmith/issues/1009)) ([4e1d675](https://github.com/mandakan/splitsmith/commit/4e1d6751c4c3d48e8b34b03705992968aef378f0))
* **ui:** Audit on the primitives with beep confirmation as step 1 (UX PR 5) ([#991](https://github.com/mandakan/splitsmith/issues/991)) ([20301c5](https://github.com/mandakan/splitsmith/commit/20301c5d6e74e2eea74359146202c03b0a4185e9))
* **ui:** CamOptionsPanel for secondary cams and PiP layout ([#974](https://github.com/mandakan/splitsmith/issues/974) item A) ([#987](https://github.com/mandakan/splitsmith/issues/987)) ([44d32db](https://github.com/mandakan/splitsmith/commit/44d32db1deff30d3a12a05c0aff40c02e3ce26c7))
* **ui:** Coach and Compare on the primitives with the time budget (UX PR 7) ([#997](https://github.com/mandakan/splitsmith/issues/997)) ([9da1ad6](https://github.com/mandakan/splitsmith/commit/9da1ad64a7d3749cfae825fdc2ceb52249484e08))
* **ui:** Export mounts the card, cam and YouTube rows on the rebuilt page ([#1003](https://github.com/mandakan/splitsmith/issues/1003)) ([deed225](https://github.com/mandakan/splitsmith/commit/deed225ad51d452d207e2566595b9bdb87de6bae))
* **ui:** Footage page with the coverage matrix and the clip sheet (UX PR 6) ([#994](https://github.com/mandakan/splitsmith/issues/994)) ([040db92](https://github.com/mandakan/splitsmith/commit/040db920d6d31e71425a0a60eb2342975d25cc5d))
* **ui:** Matches, Export, Account on the primitives; Triage and Jobs routes retired (UX PR 8) ([#1001](https://github.com/mandakan/splitsmith/issues/1001)) ([c865662](https://github.com/mandakan/splitsmith/commit/c865662ad5b654a578ca9cda749892f2ac31f3d4))
* **ui:** one-bar shell, progress strip, grouped nav and the budget primitives ([#978](https://github.com/mandakan/splitsmith/issues/978)) ([1f49956](https://github.com/mandakan/splitsmith/commit/1f49956d7b92e64158d1518ec11df407ba363fe7))
* **ui:** Overview is the stage pipeline table ([#981](https://github.com/mandakan/splitsmith/issues/981)) ([14e5012](https://github.com/mandakan/splitsmith/commit/14e50126c8ae4e485518df5da9a97c52239b2f26))
* **ui:** RenderOptionsPanel for generated cards and the stage summary ([#974](https://github.com/mandakan/splitsmith/issues/974) items C, D) ([#985](https://github.com/mandakan/splitsmith/issues/985)) ([9a523ed](https://github.com/mandakan/splitsmith/commit/9a523ed394da8008b4601e91030d388c23e4a96a))
* **ui:** Splits page, stage page and share surface on the primitives (UX PR 4) ([#988](https://github.com/mandakan/splitsmith/issues/988)) ([4025db8](https://github.com/mandakan/splitsmith/commit/4025db8a7cc4d7d7dfc9cc2080f1358fc030630e))


### Bug Fixes

* **compare:** cut each grid tile's audio with atrim from an unseeked read of its trim ([#999](https://github.com/mandakan/splitsmith/issues/999)) ([1750bd0](https://github.com/mandakan/splitsmith/commit/1750bd0620b605919f8a33188818ac53e091346f))
* **mp4:** cut a stage's audio with atrim from an unseeked read; input-side -ss mis-cut it ([#996](https://github.com/mandakan/splitsmith/issues/996)) ([ff2956a](https://github.com/mandakan/splitsmith/commit/ff2956a34ae3f0f6d9d2b05980165ab88006d016))
* **scripts:** demo seeder keeps the draw fixed when stretching a shot sequence ([#1008](https://github.com/mandakan/splitsmith/issues/1008)) ([5ce832e](https://github.com/mandakan/splitsmith/commit/5ce832e85814aa501d058700cadc9d1b87deeb47))
* **ui:** demo seeder writes the match stage table and a second shooter; audit draw counts from the beep ([#1005](https://github.com/mandakan/splitsmith/issues/1005)) ([cc8dd5f](https://github.com/mandakan/splitsmith/commit/cc8dd5fbf523485a8eeafd986b1cce4cf9e9ccb0))
* **ui:** share bar names the match on a phone; marketing deploy installs wrangler ([#1010](https://github.com/mandakan/splitsmith/issues/1010)) ([d43752f](https://github.com/mandakan/splitsmith/commit/d43752fe54064cdea3f6c86f074d8acbfe15e323))
* **ui:** six defects found in the UX review ([#970](https://github.com/mandakan/splitsmith/issues/970)) ([25fc8e8](https://github.com/mandakan/splitsmith/commit/25fc8e80593c6e652ca543422088ba57daba37e1))


### Documentation

* CLAUDE.md no-go list after UX PR 4 ([#989](https://github.com/mandakan/splitsmith/issues/989)) ([786451a](https://github.com/mandakan/splitsmith/commit/786451afce673c2885ae9e9779f0ba2c0a377bdc))
* rendered cards and stage summaries ([#973](https://github.com/mandakan/splitsmith/issues/973), [#972](https://github.com/mandakan/splitsmith/issues/972)) ([#983](https://github.com/mandakan/splitsmith/issues/983)) ([3828941](https://github.com/mandakan/splitsmith/commit/3828941c9fc1f30bb57f4479fe6845e6e65863a7))
* UI budget conventions for parallel work ([#982](https://github.com/mandakan/splitsmith/issues/982)) ([1f65467](https://github.com/mandakan/splitsmith/commit/1f654675ca71695eac75aaf8b6d7b6635278ca4c))

## [0.34.0](https://github.com/mandakan/splitsmith/compare/v0.33.1...v0.34.0) (2026-09-13)


### Features

* **results:** play one shooter's audited stages back to back ([#967](https://github.com/mandakan/splitsmith/issues/967)) ([0176f03](https://github.com/mandakan/splitsmith/commit/0176f03c1cfdcf3431688811a5b96340e87b5aff))
* **ui:** deep-link a synced match's local Results tab to its hosted share surface ([#966](https://github.com/mandakan/splitsmith/issues/966)) ([15d9d32](https://github.com/mandakan/splitsmith/commit/15d9d328b745413b076c5ea9509e53634ef7b9e2))


### Bug Fixes

* **ui:** keep the "Open on splitsmith.app" link once a match has been pushed ([#965](https://github.com/mandakan/splitsmith/issues/965)) ([ecb7be5](https://github.com/mandakan/splitsmith/commit/ecb7be52575185ff30cac2b852e4b7078925a3e2))
* **ui:** rebind waveform zoom to + / 0 / - so it works in Safari ([#969](https://github.com/mandakan/splitsmith/issues/969)) ([20716e2](https://github.com/mandakan/splitsmith/commit/20716e2a9f771c3e5d5b31f6f6c9a4d476fb3ec7))

## [0.33.1](https://github.com/mandakan/splitsmith/compare/v0.33.0...v0.33.1) (2026-09-13)


### Bug Fixes

* **beep:** saturate silence-preference so loudness stops deciding the ranking ([#950](https://github.com/mandakan/splitsmith/issues/950)) ([2f9e7d2](https://github.com/mandakan/splitsmith/commit/2f9e7d26b24bfaaec12050edb210903511cb77b0))
* **docker:** bump the ffmpeg build pin to a release that still exists ([#962](https://github.com/mandakan/splitsmith/issues/962)) ([14170e5](https://github.com/mandakan/splitsmith/commit/14170e55169e555330b8522b124b7dac048c9af7))
* **ui:** point the scoreboard match link at /match, not the bare id path ([#954](https://github.com/mandakan/splitsmith/issues/954)) ([860d4b1](https://github.com/mandakan/splitsmith/commit/860d4b1f77e00a22607ff2eb8146d09f7793a72b))


### Documentation

* add interactive system architecture diagram ([#957](https://github.com/mandakan/splitsmith/issues/957)) ([c724fac](https://github.com/mandakan/splitsmith/commit/c724fac71c28192e294dbf0326e306ad951e6f0e))
* add lifecycle, detection workflow, share-link sequence and ER diagrams ([#958](https://github.com/mandakan/splitsmith/issues/958)) ([38085d9](https://github.com/mandakan/splitsmith/commit/38085d928dddfefff41da23ca84cf15b6876cf5b))
* correct the beep auto-trust default and the ready-status docstring ([#959](https://github.com/mandakan/splitsmith/issues/959)) ([7766293](https://github.com/mandakan/splitsmith/commit/7766293781923053d92e6e9301f2c88fed345240))
* render the architecture diagrams inline on GitHub as Mermaid ([#961](https://github.com/mandakan/splitsmith/issues/961)) ([677f78d](https://github.com/mandakan/splitsmith/commit/677f78d95e72d09aa604bea0aa780c12b2b54603))


### Build / CI

* check the ffmpeg build pin daily before upstream prunes it ([#963](https://github.com/mandakan/splitsmith/issues/963)) ([be63955](https://github.com/mandakan/splitsmith/commit/be639555971663348fc07e007ffc186086afc935))

## [0.33.0](https://github.com/mandakan/splitsmith/compare/v0.32.2...v0.33.0) (2026-08-18)


### Features

* **cleanup:** gate irreplaceable files on the CLI, and make the freed figure visible ([#925](https://github.com/mandakan/splitsmith/issues/925)) ([6b1c59c](https://github.com/mandakan/splitsmith/commit/6b1c59c88484611ada40ccb6bb38c89b4e691789))
* **cleanup:** reclaim space on hosted, and give the dialog a caller ([#921](https://github.com/mandakan/splitsmith/issues/921)) ([8d96819](https://github.com/mandakan/splitsmith/commit/8d968191b83ebc2f7ecb007ccbbd0a86ea4783dc))
* **dev:** eval the filtered subset from the Corpus toolbar ([#941](https://github.com/mandakan/splitsmith/issues/941)) ([a8e2742](https://github.com/mandakan/splitsmith/commit/a8e27423d044b6a1b4ddcd6701098b37c7a25fa4))
* **dev:** full-stage playback + one synced playhead on the workbench ([#943](https://github.com/mandakan/splitsmith/issues/943)) ([32df8c1](https://github.com/mandakan/splitsmith/commit/32df8c1a73e26517ff32c639935d92d2b37559f4))
* **dev:** honest post-build flow -- real numbers, no promote theater ([#946](https://github.com/mandakan/splitsmith/issues/946)) ([8ccd6c6](https://github.com/mandakan/splitsmith/commit/8ccd6c653ee02c52ff605774916791c88e0f0117))
* **dev:** review state and model membership on the corpus ([#936](https://github.com/mandakan/splitsmith/issues/936)) ([d853971](https://github.com/mandakan/splitsmith/commit/d853971cd24715b5d62ad2d1b59545530461ff16))
* **dev:** the labeling workbench belongs to Review, and Review can eval ([#942](https://github.com/mandakan/splitsmith/issues/942)) ([de4debd](https://github.com/mandakan/splitsmith/commit/de4debd4ffdbd5ee1da0bc0e1d1a1c5416ebb81c))
* **exports:** persistent export-run history ([#629](https://github.com/mandakan/splitsmith/issues/629)) ([bfe6ad4](https://github.com/mandakan/splitsmith/commit/bfe6ad4f17be8ffe4b80e5581d0d6cb202152e9c))
* **model:** ship ensemble v2026.08.17 with the 48-fixture HFO corpus ([#948](https://github.com/mandakan/splitsmith/issues/948)) ([f36fd75](https://github.com/mandakan/splitsmith/commit/f36fd75c5070967239807284612590bb5cbc36de))


### Bug Fixes

* **api:** gate the cleanup endpoint on the same opt-in the CLI and dialog use ([#927](https://github.com/mandakan/splitsmith/issues/927)) ([6618070](https://github.com/mandakan/splitsmith/commit/661807021d922b3c686191d72d84442725e64fb1)), closes [#926](https://github.com/mandakan/splitsmith/issues/926)
* **dev:** distinct FP colour in the lab outcome palette ([#937](https://github.com/mandakan/splitsmith/issues/937)) ([65a0bb6](https://github.com/mandakan/splitsmith/commit/65a0bb6c88309d5c837a684bb4e5384d0f11328d))
* **dev:** FN rows get the subclass vocabulary in the label dropdown ([#938](https://github.com/mandakan/splitsmith/issues/938)) ([c63c3b5](https://github.com/mandakan/splitsmith/commit/c63c3b5ef67d746215ad0ae19b9c0906116ab788))
* **dev:** one scroll surface per pane on the labeling page ([#939](https://github.com/mandakan/splitsmith/issues/939)) ([43875a5](https://github.com/mandakan/splitsmith/commit/43875a5faec35ad04fac1f128b63a22230abb602))
* **dev:** the labeling aside never scrolls ([#940](https://github.com/mandakan/splitsmith/issues/940)) ([33e88df](https://github.com/mandakan/splitsmith/commit/33e88df52f2490ef12a07e6d8d26c11b6f4ddc30))
* **dev:** wire Approve to corpus, and Retrain re-attaches to its job ([#944](https://github.com/mandakan/splitsmith/issues/944)) ([7ea6769](https://github.com/mandakan/splitsmith/commit/7ea67690075c143caa2bc017bc2f45a8454dd8a4))
* **jobs:** a SystemExit in a job body fails the job instead of hanging it ([#945](https://github.com/mandakan/splitsmith/issues/945)) ([9012d4c](https://github.com/mandakan/splitsmith/commit/9012d4c7a5f0fcc1ecad017094d8884309ef3f58))
* **lab:** route each fixture's camera class through the eval ensemble ([#947](https://github.com/mandakan/splitsmith/issues/947)) ([95d02a8](https://github.com/mandakan/splitsmith/commit/95d02a81b991d4f1845aff65477cd3875aeb6513))


### Refactors

* **sync:** delete the unreachable clause in the delete-corroboration ([#860](https://github.com/mandakan/splitsmith/issues/860)) ([110a680](https://github.com/mandakan/splitsmith/commit/110a6808735affb5e802c7fb99d01c899b6a8d08))

## [0.32.2](https://github.com/mandakan/splitsmith/compare/v0.32.1...v0.32.2) (2026-08-15)


### Performance

* **docker:** ship ffmpeg's shared build, not two copies of every codec ([#916](https://github.com/mandakan/splitsmith/issues/916)) ([48604b9](https://github.com/mandakan/splitsmith/commit/48604b937aac68ce1151a83894d81d8fb9f2fc64))
* **docker:** stop baking the 450 MB model cache into the image ([#918](https://github.com/mandakan/splitsmith/issues/918)) ([0607649](https://github.com/mandakan/splitsmith/commit/060764982fc46fe4bf4934b83bb63d412664b458))

## [0.32.1](https://github.com/mandakan/splitsmith/compare/v0.32.0...v0.32.1) (2026-08-15)


### Bug Fixes

* **docker:** pull ffmpeg from a pinned GitHub release, checksum it before extracting ([#914](https://github.com/mandakan/splitsmith/issues/914)) ([e1611b3](https://github.com/mandakan/splitsmith/commit/e1611b35da0511738cf511e51d215a8cc8ac1d62))

## [0.32.0](https://github.com/mandakan/splitsmith/compare/v0.31.0...v0.32.0) (2026-08-14)


### ⚠ BREAKING CHANGES

* **dev:** delete the legacy Lab page ([#897](https://github.com/mandakan/splitsmith/issues/897))

### Features

* **desktop:** refresh the linked account's display name ([#877](https://github.com/mandakan/splitsmith/issues/877)) ([bbc3f78](https://github.com/mandakan/splitsmith/commit/bbc3f781c788f06ade097fb31d14d9e1521bbe04))
* **dev:** delete the legacy Lab page ([#897](https://github.com/mandakan/splitsmith/issues/897)) ([cb5705c](https://github.com/mandakan/splitsmith/commit/cb5705cbf80ec8d727d972fb70e897fcdbdd9f97))
* **dev:** full-page fixture detail with labeling at /dev/corpus/:slug ([#893](https://github.com/mandakan/splitsmith/issues/893)) ([cbaae33](https://github.com/mandakan/splitsmith/commit/cbaae33b41c85b4fa1fe8168b14aee2344a5f094))
* **dev:** promotion on Corpus, tuning + sweeps on Validate ([#896](https://github.com/mandakan/splitsmith/issues/896)) ([9d6d591](https://github.com/mandakan/splitsmith/commit/9d6d5914bedae905555287c5d471d6cf78ac0c90))
* **dev:** review queue items deep-link to the fixture detail page for labeling ([#912](https://github.com/mandakan/splitsmith/issues/912)) ([bb8506d](https://github.com/mandakan/splitsmith/commit/bb8506d12ce0aa6ddeaa73bbbfe92cb3083f4914))
* **lab:** scoped eval merges into a same-config cached run ([#891](https://github.com/mandakan/splitsmith/issues/891)) ([1af97f8](https://github.com/mandakan/splitsmith/commit/1af97f8edae286902f15db16a5f88a2f8193ef46))
* **lab:** shooter selector in the batch-promote panel, all selected by default ([#886](https://github.com/mandakan/splitsmith/issues/886)) ([fac2759](https://github.com/mandakan/splitsmith/commit/fac2759cbf32c4f41a4b55aec1a614a2ac2fe466))


### Bug Fixes

* **agent-gpu:** force clean onnxruntime-gpu reinstall in the swap ([#880](https://github.com/mandakan/splitsmith/issues/880)) ([3bb889b](https://github.com/mandakan/splitsmith/commit/3bb889b68b63d5e91c7f773a60b4fb57060ca25a))
* **dev:** fixture-detail polish -- fetch-error state, filtered prev/next, accent nits ([#909](https://github.com/mandakan/splitsmith/issues/909)) ([39653e9](https://github.com/mandakan/splitsmith/commit/39653e9df68ee54e8fa79851f6304e362c8f1f01))
* **dev:** gate the fixture-detail auto-eval on hydration, not a 250ms timer ([#903](https://github.com/mandakan/splitsmith/issues/903)) ([d410028](https://github.com/mandakan/splitsmith/commit/d410028427e6054bd2f7754f06d6bfd62b056cf6))
* **dev:** one consensus control on Validate, ranged to the real 3-voter ensemble ([#910](https://github.com/mandakan/splitsmith/issues/910)) ([8012140](https://github.com/mandakan/splitsmith/commit/8012140b1bdbd5d6decd40e76fbeff8e254e1c6e))
* **lab:** explain the pre-eval state and offer a per-fixture eval ([#887](https://github.com/mandakan/splitsmith/issues/887)) ([5c64d18](https://github.com/mandakan/splitsmith/commit/5c64d187b439882bf7003b9f465b1aef7ad06fa9))
* **lab:** scroll the fixture detail drawer into view on row click ([#888](https://github.com/mandakan/splitsmith/issues/888)) ([2237ac5](https://github.com/mandakan/splitsmith/commit/2237ac581ec3959263fb5f97c55f81f6bb03b0f9))
* **lab:** separate the shooter slug from the fixture slug in promote ([#885](https://github.com/mandakan/splitsmith/issues/885)) ([6dec3e0](https://github.com/mandakan/splitsmith/commit/6dec3e07d9d362d926457ae6e87d804ae20f68ca))
* **ui:** give the dev-mode Lab an explicit match context ([#883](https://github.com/mandakan/splitsmith/issues/883)) ([b1be1c5](https://github.com/mandakan/splitsmith/commit/b1be1c5321e627dce09b1f03568d8e9a344126d7))
* **ui:** thread the chosen match through mode flips and dev-mode picks ([#884](https://github.com/mandakan/splitsmith/issues/884)) ([3d6d9d5](https://github.com/mandakan/splitsmith/commit/3d6d9d5f67eb276b79b8170389ce838086575ea5))


### Refactors

* **dev:** drop the legacy compat shims from the shared lab components ([#911](https://github.com/mandakan/splitsmith/issues/911)) ([9e23cfd](https://github.com/mandakan/splitsmith/commit/9e23cfd755376a9d01b94ea8e1713ca64b0a7d31))
* **lab:** extract lab primitives to components/lab ([#890](https://github.com/mandakan/splitsmith/issues/890)) ([81b5dd6](https://github.com/mandakan/splitsmith/commit/81b5dd6fce623b11f03741d7a5c9b7e4f2c8a90e))


### Build / CI

* no workflow applies a migration -- gate it ([#876](https://github.com/mandakan/splitsmith/issues/876)) ([89dd37b](https://github.com/mandakan/splitsmith/commit/89dd37bb7d0132201fa2ab70b3d2fdc39cdcc5fc))

## [0.31.0](https://github.com/mandakan/splitsmith/compare/v0.30.0...v0.31.0) (2026-08-14)


### Features

* pin camera streams to the measured clip kind ([#874](https://github.com/mandakan/splitsmith/issues/874)) ([0267be8](https://github.com/mandakan/splitsmith/commit/0267be8f725038324fa2b2cdba5bc0424b9ad507))
* **ui:** mobile audit screen (mobile audit design, step 6) ([6abcd80](https://github.com/mandakan/splitsmith/commit/6abcd80b8a2cb0078f29ab7f7b1e0b1acc586a91))


### Bug Fixes

* **ui:** video kind from peaks flag, dirty-guard on back, guarded 409 reload ([54f402d](https://github.com/mandakan/splitsmith/commit/54f402d2ccbf4db2c07bd36578cccc5a5562ac9e))


### Refactors

* **ui:** camera polish follow-ups from [#868](https://github.com/mandakan/splitsmith/issues/868) review ([#871](https://github.com/mandakan/splitsmith/issues/871)) ([9c9d62d](https://github.com/mandakan/splitsmith/commit/9c9d62d9249a7d9aaa915b27393136f86bf6e54c))

## [0.30.0](https://github.com/mandakan/splitsmith/compare/v0.29.0...v0.30.0) (2026-08-14)


### Features

* **account:** a display name accounts can set, and codes that tell commenters apart ([#869](https://github.com/mandakan/splitsmith/issues/869)) ([4651b01](https://github.com/mandakan/splitsmith/commit/4651b01c067396c24f842a60ab15094f5f0e1560))
* **share:** timestamped comments on shared stage video ([#866](https://github.com/mandakan/splitsmith/issues/866)) ([1a11a22](https://github.com/mandakan/splitsmith/commit/1a11a22bf574b9791ddaea872176949591462b54))
* **ui:** camera selection on shared and owner match views ([#868](https://github.com/mandakan/splitsmith/issues/868)) ([78c915b](https://github.com/mandakan/splitsmith/commit/78c915b8f10c3a40cb1f21dad6ff628591b39944))


### Build / CI

* verify Railway deploys via deployment status, not the log stream ([#864](https://github.com/mandakan/splitsmith/issues/864)) ([86ef884](https://github.com/mandakan/splitsmith/commit/86ef8845256b3b5a2e2acddd328f1902d3d469e4)), closes [#863](https://github.com/mandakan/splitsmith/issues/863)

## [0.29.0](https://github.com/mandakan/splitsmith/compare/v0.28.0...v0.29.0) (2026-08-13)


### Features

* **sync:** shots become a first-class synced entity ([#848](https://github.com/mandakan/splitsmith/issues/848)) ([8ab16a8](https://github.com/mandakan/splitsmith/commit/8ab16a8f6079aa9c4f595567453460cb79b80a7d))


### Bug Fixes

* **test:** make the mode-resolution gate test load-independent ([#859](https://github.com/mandakan/splitsmith/issues/859)) ([99d3a4d](https://github.com/mandakan/splitsmith/commit/99d3a4d241bbbefd2442e3ba628da990488c2628))
* **ui:** a reset re-detect records the shots it wipes ([#856](https://github.com/mandakan/splitsmith/issues/856)) ([f067fba](https://github.com/mandakan/splitsmith/commit/f067fba36525327b128c4bc153525a0b1e0e1fbd)), closes [#842](https://github.com/mandakan/splitsmith/issues/842)
* **ui:** apply PATCH-returned WorkerView instead of refetching the roster ([#579](https://github.com/mandakan/splitsmith/issues/579)) ([#862](https://github.com/mandakan/splitsmith/issues/862)) ([0fb3025](https://github.com/mandakan/splitsmith/commit/0fb302578744077d051ee8be903f06a8f4aa919b))
* **ui:** candidate numbers are never reused within a stage ([#857](https://github.com/mandakan/splitsmith/issues/857)) ([d0113f1](https://github.com/mandakan/splitsmith/commit/d0113f1e0e9e18af18c024ebe8f532360e2338b6)), closes [#842](https://github.com/mandakan/splitsmith/issues/842)
* **ui:** deriveMarkers no longer double-emits a candidate-matched shot ([#852](https://github.com/mandakan/splitsmith/issues/852)) ([4a09719](https://github.com/mandakan/splitsmith/commit/4a09719799a4169d71d40dfdb2b1f9f4cca5c33f)), closes [#847](https://github.com/mandakan/splitsmith/issues/847)
* **ui:** hosted export downloads survive a reload ([#858](https://github.com/mandakan/splitsmith/issues/858)) ([86753e1](https://github.com/mandakan/splitsmith/commit/86753e11781021e794a19d0a60051b5d0ab5318a))
* **ui:** reject non-finite floats at the audit save boundary ([#853](https://github.com/mandakan/splitsmith/issues/853)) ([e1f2be8](https://github.com/mandakan/splitsmith/commit/e1f2be807b7039959f49dbebffb2b8dfeb39113c)), closes [#843](https://github.com/mandakan/splitsmith/issues/843)
* **ui:** repoint the coach PATCH at the by-id route ([#844](https://github.com/mandakan/splitsmith/issues/844)) ([ae4ee6a](https://github.com/mandakan/splitsmith/commit/ae4ee6ae8986b54dddb374e78a472f4ef0726606))
* **ui:** scope SyncCard to its own match ([#861](https://github.com/mandakan/splitsmith/issues/861)) ([4f2ae12](https://github.com/mandakan/splitsmith/commit/4f2ae121fe75f68138e7b0b164d53000caaf777b))


### Refactors

* **sync:** promote the names two sync modules already share ([#854](https://github.com/mandakan/splitsmith/issues/854)) ([7aabd60](https://github.com/mandakan/splitsmith/commit/7aabd60ce737419e52a4a820a2d887cc9b600bcb)), closes [#845](https://github.com/mandakan/splitsmith/issues/845)

## [0.28.0](https://github.com/mandakan/splitsmith/compare/v0.27.0...v0.28.0) (2026-08-12)


### Features

* compare share OG shell, meta and card - closes the compare unfurl gap ([95bad24](https://github.com/mandakan/splitsmith/commit/95bad242d1e3125f51650868e76ca0fb28d10053))
* moment badge on stage cards and new CompareCard model ([4aec17d](https://github.com/mandakan/splitsmith/commit/4aec17d3c76be8d9a64f64c394d0aed0b3a8bf71))
* moment deep links - share exact timestamps on video and compare pages ([0a8b3b6](https://github.com/mandakan/splitsmith/commit/0a8b3b6e394b013c5ab7a7383096fec3ae98dcb9))
* moment-aware stage OG cards, meta and shell forwarding ([eae4f3e](https://github.com/mandakan/splitsmith/commit/eae4f3e959056d44434b61a4d9c955133f587506))
* **ui:** apply moment deep links on the compare page ([d567641](https://github.com/mandakan/splitsmith/commit/d567641976fb1ca0f79689d234ddaaf4ecd56b54))
* **ui:** copy link at moment and track marker on the compare page ([8bbea46](https://github.com/mandakan/splitsmith/commit/8bbea46c047310fb093660f714685dcf873bbbcf))
* **ui:** moment marker, one-shot paused seek and copy hook in ResultsPlayer ([13cc1e1](https://github.com/mandakan/splitsmith/commit/13cc1e1baab301698612104b0c3511762d980942))
* **ui:** moment polish - dedicated marker color, who cap parity, re-arm on new moment, share-aware copy ([28470a5](https://github.com/mandakan/splitsmith/commit/28470a5dbfd7093d86186a6664532a541a40c863))
* **ui:** Moment type with URL serializer for timestamp deep links ([b1ce96d](https://github.com/mandakan/splitsmith/commit/b1ce96dcd1b1108d00b4fe3f2cccffb9812bec93))
* **ui:** share-aware copy-link-at-moment on owner pages ([0061ac3](https://github.com/mandakan/splitsmith/commit/0061ac361656f62db77f877f03e72c0d5202218d))
* **ui:** timestamp deep links on the results video page ([77ea8c5](https://github.com/mandakan/splitsmith/commit/77ea8c5c938b6b22e38df84d8d61302c5ce301a8))
* uncached moment-card render path and CompareCard dispatch ([7b59b4e](https://github.com/mandakan/splitsmith/commit/7b59b4ee1772f9295d9f13e1680444b5a6a2c141))


### Bug Fixes

* **moment:** dedicated color token, who cap parity, re-arm on moment change ([599c265](https://github.com/mandakan/splitsmith/commit/599c265100918f661f4f1e85a2b42ee103e465db))
* preserve RasterizerUnavailableError detail in share card render fallback ([8ec089d](https://github.com/mandakan/splitsmith/commit/8ec089dd510f9e33601eece951938539ae059bae))
* **share-card:** compare card headline carries shooter names, not "Compare" ([be67f77](https://github.com/mandakan/splitsmith/commit/be67f7765be7ed98a7a1591e0bd04424c1131c0a))
* **share:** validate compare stage number, widen png type, clamp moment t ([99d6b89](https://github.com/mandakan/splitsmith/commit/99d6b89c1eb8dce2ce63d24c71e8200eaf858b58))
* single ASCII dash in new test docstrings ([f5d6023](https://github.com/mandakan/splitsmith/commit/f5d6023dce6cd1b3337c182b95b5927fb0db466d))


### Documentation

* moment deep links design spec ([b06b61e](https://github.com/mandakan/splitsmith/commit/b06b61ea8b4c17093de2a5a5e55339d68605e422))
* moment deep links implementation plan ([84d2cb5](https://github.com/mandakan/splitsmith/commit/84d2cb575072d76ace81d19962d6f5a086db1ded))

## [0.27.0](https://github.com/mandakan/splitsmith/compare/v0.26.0...v0.27.0) (2026-08-12)


### Features

* add scope column to share_tokens, resolver surfaces it ([#779](https://github.com/mandakan/splitsmith/issues/779)) ([fc2eb34](https://github.com/mandakan/splitsmith/commit/fc2eb34cfefc9eaada8dce6e94c8f57f48783f09))
* match capability model - one table for guard and payload ([#756](https://github.com/mandakan/splitsmith/issues/756)) ([1be2a46](https://github.com/mandakan/splitsmith/commit/1be2a46c46a8032bbf55d90161adb6dc0ffd75b5))
* match writability as a server-derived capability ([#756](https://github.com/mandakan/splitsmith/issues/756)) ([1266623](https://github.com/mandakan/splitsmith/commit/1266623cab66cad1f0f54aba67bfca08afb939a3))
* read-scoped share requests run READ ONLY transactions ([#779](https://github.com/mandakan/splitsmith/issues/779)) ([ed19e06](https://github.com/mandakan/splitsmith/commit/ed19e06ce9e34283188c943ffe8bc2b67ae05b03))
* scope-keyed read-only defense for share requests ([#779](https://github.com/mandakan/splitsmith/issues/779)) ([bb763b5](https://github.com/mandakan/splitsmith/commit/bb763b5647769f491367a4c4f4c45a6dcb992f5b))
* serialize match capabilities on project, shooter-list, beep-queue payloads ([#756](https://github.com/mandakan/splitsmith/issues/756)) ([acbeb96](https://github.com/mandakan/splitsmith/commit/acbeb962a690510fecf349c74dc171586ca7c5aa))
* share middleware pins token scope in a db-layer ContextVar ([#779](https://github.com/mandakan/splitsmith/issues/779)) ([e7f2a5a](https://github.com/mandakan/splitsmith/commit/e7f2a5a0da4a077f87e556e045c952f1793d0284))
* state stores refuse mutations under read-scoped share requests ([#779](https://github.com/mandakan/splitsmith/issues/779)) ([9a2c7b3](https://github.com/mandakan/splitsmith/commit/9a2c7b3a43a9a8009ca94a2055d63d5905ecf2a4))
* **sync:** remote snippet GC - push deletes beep_review objects for reviewed videos ([#821](https://github.com/mandakan/splitsmith/issues/821)) ([915959e](https://github.com/mandakan/splitsmith/commit/915959e2c484ce181f48f661aecf49c16f3087df))
* **ui:** capability-gate beep re-detect, exports, and trim rebuild ([#756](https://github.com/mandakan/splitsmith/issues/756)) ([7e5e2ed](https://github.com/mandakan/splitsmith/commit/7e5e2edb94f58b10823376df44aee79c9fdbcc91))
* **ui:** Home and Ingest gate edit affordances on the capability set ([#756](https://github.com/mandakan/splitsmith/issues/756)) ([123a1bd](https://github.com/mandakan/splitsmith/commit/123a1bda9fca92260470c766c6cb59f8821ef774))
* **ui:** MatchCapability type, capabilityDenied helper, capability-keyed banner ([#756](https://github.com/mandakan/splitsmith/issues/756)) ([f802cd8](https://github.com/mandakan/splitsmith/commit/f802cd80e26644a721cedecd7c57f5ef18e1db20))


### Bug Fixes

* ASCII single-dash + precise dep claim in share_guard import comment ([5bfd830](https://github.com/mandakan/splitsmith/commit/5bfd830f5b8d4066c1812249b915cae5928f811e))
* device-flow and shell hardening wave ([#734](https://github.com/mandakan/splitsmith/issues/734) [#735](https://github.com/mandakan/splitsmith/issues/735) [#736](https://github.com/mandakan/splitsmith/issues/736) [#737](https://github.com/mandakan/splitsmith/issues/737) [#738](https://github.com/mandakan/splitsmith/issues/738) [#739](https://github.com/mandakan/splitsmith/issues/739) [#725](https://github.com/mandakan/splitsmith/issues/725)) ([78e22f1](https://github.com/mandakan/splitsmith/commit/78e22f12cd672a30ef50c15e558f37cf7512412f))
* fail-closed share scope check + wider byte-identity net ([#779](https://github.com/mandakan/splitsmith/issues/779) review) ([7ab4128](https://github.com/mandakan/splitsmith/commit/7ab41282a131cc10300114124fc2da90e10890cc))
* final review wave - honest revoke-failure comment, stale-comment sweep, repoint ordering test ([#737](https://github.com/mandakan/splitsmith/issues/737) [#738](https://github.com/mandakan/splitsmith/issues/738)) ([2a5e326](https://github.com/mandakan/splitsmith/commit/2a5e3260edf165f00f0ec1d4f9454e77d85db45c))
* one honest proxy_ready everywhere; mirror copy stops promising a proxy ([#821](https://github.com/mandakan/splitsmith/issues/821)) ([d11cc5b](https://github.com/mandakan/splitsmith/commit/d11cc5be62118a187f580f97f105fd9d70c74e14))
* scope beep-queue snippet listing to beep_review prefixes ([#821](https://github.com/mandakan/splitsmith/issues/821)) ([5cabb02](https://github.com/mandakan/splitsmith/commit/5cabb020e336f711a0e39203c3f5ce8f0956ebfa))
* **sync:** beep-review sync follow-ups - snippet GC, honest proxy_ready, merge gating ([#821](https://github.com/mandakan/splitsmith/issues/821)) ([5016549](https://github.com/mandakan/splitsmith/commit/5016549652a62375a3357879df5958a8f2999eae))
* **sync:** confirm-only beep writes merge without re-trim/re-detect ([#821](https://github.com/mandakan/splitsmith/issues/821)) ([9db46a2](https://github.com/mandakan/splitsmith/commit/9db46a27f1a0b9928d84871d32593e244db2fea2))
* **sync:** per-subdir extension sets in the media key gate ([#821](https://github.com/mandakan/splitsmith/issues/821)) ([4b1a02f](https://github.com/mandakan/splitsmith/commit/4b1a02fdeb340c5a9175e560773778810e893cca))
* **ui:** Add more click surfaces read-only message instead of silent no-op ([0ee33a3](https://github.com/mandakan/splitsmith/commit/0ee33a31be553297d743ff0135e49de1cbc75695))
* **ui:** close the [#836](https://github.com/mandakan/splitsmith/issues/836) pre-release findings (scoreboard gate, honest ingest copy) ([a563345](https://github.com/mandakan/splitsmith/commit/a563345e7453b516f622255c3165115b5ef00f79))
* **ui:** correct Compare share-mount comment, test the trim-rebuild capability gate ([607abaa](https://github.com/mandakan/splitsmith/commit/607abaa751b7e13223fa81de271187d7a208deb4))
* **ui:** gate hosted drop and Shooters page on edit capability ([#756](https://github.com/mandakan/splitsmith/issues/756) review) ([8f8d835](https://github.com/mandakan/splitsmith/commit/8f8d835286f2c2485f21c747cfd9c6ff8d244690))
* **ui:** gate scoreboard connect, disable mirror row controls, honest ingest copy ([#836](https://github.com/mandakan/splitsmith/issues/836)) ([fb2182c](https://github.com/mandakan/splitsmith/commit/fb2182c6f85366fcfcfd2223dc7b22a935ef3129))
* **ui:** mirror matches never arm the proxy poll; origin typed optional ([#821](https://github.com/mandakan/splitsmith/issues/821)) ([c8a7cc5](https://github.com/mandakan/splitsmith/commit/c8a7cc5959d84af6eccbf48ffe67f1db0801eacd))
* **ui:** sign-out clears a stale load-failure flag ([#738](https://github.com/mandakan/splitsmith/issues/738)) ([9cf58bf](https://github.com/mandakan/splitsmith/commit/9cf58bf3722a1665ca127a3c4c8ff4d931b23d4e))
* **ui:** three-way origin capability mapping in MatchShell test helper ([3859684](https://github.com/mandakan/splitsmith/commit/385968496672071aa69489f71d2b6160e702a78b))


### Refactors

* mirror guard driven by the capability table ([#756](https://github.com/mandakan/splitsmith/issues/756)) ([b5cac43](https://github.com/mandakan/splitsmith/commit/b5cac4390d0cac985dcdd10e145eac066208eb9e))
* **ui:** BeepQueueResponse.origin is MatchOrigin; comment covers hosted ([#821](https://github.com/mandakan/splitsmith/issues/821)) ([1ad9331](https://github.com/mandakan/splitsmith/commit/1ad933180b3785c177940f2abb58b3c01bd07556))


### Documentation

* hardening wave implementation plans (PR 2 branch copy) ([497dd75](https://github.com/mandakan/splitsmith/commit/497dd7582536b7d0fd0dcaab9a20328ce87bc252))
* implementation plans for share-write foundation PRs A and B ([a99d59d](https://github.com/mandakan/splitsmith/commit/a99d59dd19e46259cafea844c8a2cf515c1c56fc))
* share-write foundation design spec ([#779](https://github.com/mandakan/splitsmith/issues/779) + [#756](https://github.com/mandakan/splitsmith/issues/756)) ([fd8e5ae](https://github.com/mandakan/splitsmith/commit/fd8e5ae37a25013e17b46d844a6ad24f1929b75e))

## [0.26.0](https://github.com/mandakan/splitsmith/compare/v0.25.0...v0.26.0) (2026-08-11)


### Features

* **admin-workers:** show GPU capabilities and flag outdated versions ([#830](https://github.com/mandakan/splitsmith/issues/830)) ([97cb2bf](https://github.com/mandakan/splitsmith/commit/97cb2bf37b338242da0f7172de86d90f3de26bd4))
* **results:** add per-stage compare CTA to share view and match summary ([#831](https://github.com/mandakan/splitsmith/issues/831)) ([7693e4a](https://github.com/mandakan/splitsmith/commit/7693e4a8a47786bf5a7105bfe5a60cc002e670e0))


### Documentation

* **workers:** fix native state-dir default + add PyPI/auto-update section ([#828](https://github.com/mandakan/splitsmith/issues/828)) ([f00bffe](https://github.com/mandakan/splitsmith/commit/f00bffe925f18caed1e46162d69a1b8f527e3014))

## [0.25.0](https://github.com/mandakan/splitsmith/compare/v0.24.0...v0.25.0) (2026-08-11)


### Features

* **audit:** desktop surfaces triage flag; audit save resolves it ([#823](https://github.com/mandakan/splitsmith/issues/823)) ([0afee37](https://github.com/mandakan/splitsmith/commit/0afee37905eebf847989b2c62a7ba06b8fcbe6f5))
* **coach:** exempt coach writes from the mirror read-only gate ([75f62d3](https://github.com/mandakan/splitsmith/commit/75f62d3050723eaa7d4044569feaee6d91e9a3fc))
* mobile audit triage surface (operator surfaces slice 4) ([162fc38](https://github.com/mandakan/splitsmith/commit/162fc3887ec80be574430becf68f356c4f83b137))
* mobile beep review (mobile operator surfaces slice 3) ([0fa1a1b](https://github.com/mandakan/splitsmith/commit/0fa1a1b603c6d076248a3c4742462a41e3ff58a5))
* mobile interval reclassify (slice 5) ([4fbe3eb](https://github.com/mandakan/splitsmith/commit/4fbe3ebc25c301a3da029b3a00ad7f42e5405f29))
* **sync:** generate beep review snippets for unconfirmed videos ([dfb2095](https://github.com/mandakan/splitsmith/commit/dfb2095607089baaf001a66f13a58f4524a5e642))
* **sync:** needs_attention LWW merge unit; exempt updated_at stamp from tripwire ([c54beac](https://github.com/mandakan/splitsmith/commit/c54beac9ccf253c9c02335eb4568b7f3c3cda7ca))
* **sync:** push beep review snippets with the media plan ([798e7bc](https://github.com/mandakan/splitsmith/commit/798e7bc505b303146a8ad79447fe8378af282135))
* **triage:** accept audit events count as audited status ([e63ce70](https://github.com/mandakan/splitsmith/commit/e63ce702d74c8d1a8164124aee07e71560fd0f78))
* **triage:** accept-stage endpoint with classification enforcement ([4b2a915](https://github.com/mandakan/splitsmith/commit/4b2a9152ef89aaa681f62a1642900860299f2164))
* **triage:** flag-for-desktop attention endpoint ([e4ee8d5](https://github.com/mandakan/splitsmith/commit/e4ee8d55e5c7369ee52ef0f61d468c2c3cd96187))
* **triage:** match triage aggregation endpoint ([fb1167d](https://github.com/mandakan/splitsmith/commit/fb1167d9f7a8ba477c428f79fd343ca6fed5968d))
* **triage:** mirror write gate admits accept and attention posts ([6979afb](https://github.com/mandakan/splitsmith/commit/6979afb50ba13ded965a624d8a0eb5d2973ab480))
* **triage:** summary endpoint and resolved threshold in payload ([#823](https://github.com/mandakan/splitsmith/issues/823)) ([42aca8f](https://github.com/mandakan/splitsmith/commit/42aca8f6d11f231295800c60b8cbc9d6740113e7))
* **ui:** awaiting-desktop-reprocess chip on stale stages ([a5dac8e](https://github.com/mandakan/splitsmith/commit/a5dac8ebde5628b609c2131d781132b6fb6104f1))
* **ui:** coach patch/undo builders + isShareView moved to lib ([ad4bd2c](https://github.com/mandakan/splitsmith/commit/ad4bd2cec7bed3aeae3f3ee0371967954091060b))
* **ui:** interval reclassify sheet + undo snackbar on ResultsStage ([9923b5a](https://github.com/mandakan/splitsmith/commit/9923b5a8c7a031d9e6d10eedab1f9333f8121f96))
* **ui:** mobile beep review card pager replaces DesktopGate ([ae4cc1e](https://github.com/mandakan/splitsmith/commit/ae4cc1e835296bfb80687065e7d64efd6f28bab3))
* **ui:** ReclassifySheet bottom sheet for interval classes ([470eb94](https://github.com/mandakan/splitsmith/commit/470eb944ce3f4b7d2225ad6bd87bf13182413264))
* **ui:** responsive stage triage surface at /match/:matchId/triage ([54fbd9c](https://github.com/mandakan/splitsmith/commit/54fbd9c77cd2f696e887a2068d37b45162d13c8c))
* **ui:** sheet busy feedback + roving tabindex for class chips ([eafd723](https://github.com/mandakan/splitsmith/commit/eafd723c5c899429ddf10f717cc0dded4c73dcdb))
* **ui:** Snackbar component with action button ([7422e01](https://github.com/mandakan/splitsmith/commit/7422e01d26d3b25c915fb2a2d44d2d202f675051))
* **ui:** tappable interval chips in SplitsList ([9f65800](https://github.com/mandakan/splitsmith/commit/9f658004bad676c2db5cb5ef154814fb9df98229))
* **ui:** triage api client types and mutations ([dc01649](https://github.com/mandakan/splitsmith/commit/dc01649f5d7c4960d9e01514e8004c70a74ea8d7))
* **ui:** triage nav item with flagged-for-desktop badge ([df2d895](https://github.com/mandakan/splitsmith/commit/df2d8953c8a3015c340f13df52a0832a6f5bfb18))


### Bug Fixes

* interval reclassify polish ([#826](https://github.com/mandakan/splitsmith/issues/826)) ([54f4b23](https://github.com/mandakan/splitsmith/commit/54f4b232810f66a8dc5813818f0b5b6d5600ed3f))
* **sync:** beep_review media keys pass sync validation; window + ffmpeg-error fixes ([89c6c9a](https://github.com/mandakan/splitsmith/commit/89c6c9a54f27cac3734a496bcb08b45c52c0198e))
* **sync:** needs_attention conflicts compare content, not stamps ([23a06d6](https://github.com/mandakan/splitsmith/commit/23a06d6f1d20c5919f92aff8e160bd9b10f70b00))
* **sync:** pull materializes metadata-only audit flags, tolerate naive ts ([a1bd5f5](https://github.com/mandakan/splitsmith/commit/a1bd5f59c717d80af47ad8dccae9bd171351dab8))
* triage follow-ups - flag on desktop Audit, cheap badge poll, threshold resolution ([#823](https://github.com/mandakan/splitsmith/issues/823)) ([b5df7a0](https://github.com/mandakan/splitsmith/commit/b5df7a0e4b6639b93dd00cb2c032fa093c884f0a))
* **triage:** beep-queue threshold resolution, gate pin tests, chip DOM cleanup ([#823](https://github.com/mandakan/splitsmith/issues/823)) ([17872b1](https://github.com/mandakan/splitsmith/commit/17872b110725beb01d719bf67f6c9021bed70ccf))
* **triage:** stub the doc-less flag so status doesn't stick in_progress ([d014b56](https://github.com/mandakan/splitsmith/commit/d014b569061d4ebfccda13ad1fd15bd221f5422d))
* **ui:** mirror banner constant stays sentence case - CSS uppercases the banner, apiErrorText reuses it inline ([f12c6b1](https://github.com/mandakan/splitsmith/commit/f12c6b13e9d61c40021156ccbf894e00dbcd7692))
* **ui:** mirror banner copy reflects phone-writable review actions ([16e4e53](https://github.com/mandakan/splitsmith/commit/16e4e53d949e095064f8a1189401a6bbf55fbdf8))
* **ui:** mobile beep review draft reset, timer cleanup, slider a11y ([fc3e5af](https://github.com/mandakan/splitsmith/commit/fc3e5af12890c90a08db522b7a7921b157706164))
* **ui:** stable Snackbar auto-dismiss timer + destructive error tone ([3dd41e8](https://github.com/mandakan/splitsmith/commit/3dd41e8c43f224a2df514af7cb5be7f19cf97258))
* **ui:** staleness chip ignores ignored videos and missing beeps ([30fc697](https://github.com/mandakan/splitsmith/commit/30fc697c2d7c0c3e5a845bb747815fdd37ed3e09))
* **ui:** trim both sides of coach note comparison; exact seek-row test name ([972bc1f](https://github.com/mandakan/splitsmith/commit/972bc1f033bf5f7982532413bdbe788dd6ad7cb7))
* **ui:** undo double-tap guard, stale-close guard, friendly patch error ([6cf7503](https://github.com/mandakan/splitsmith/commit/6cf7503a603e820d7ec0e3b94c5623a7c8dff79f))


### Refactors

* **ui:** BeepQueueResponse.origin is required, matching the backend ([88a32fa](https://github.com/mandakan/splitsmith/commit/88a32fa340474f4e483a88269970b2aaa2ca27fe))
* **ui:** extract useBeepQueue hook from BeepReview ([4b9d3b6](https://github.com/mandakan/splitsmith/commit/4b9d3b602c0bf1cbd3645882ae401dad0fc39370))
* **ui:** optional AnomalyChips onJump; MobileConfirmSheet ReactNode body ([4ff445e](https://github.com/mandakan/splitsmith/commit/4ff445eeb4ba669db225138671881e59b6be2ddd))
* **ui:** triage summary poll and payload-driven confidence threshold ([#823](https://github.com/mandakan/splitsmith/issues/823)) ([5a405fb](https://github.com/mandakan/splitsmith/commit/5a405fbcaae8d806c2469a4121c6f0eb64ed7273))


### Documentation

* mobile audit triage plan (slice 4) ([e722770](https://github.com/mandakan/splitsmith/commit/e722770f3364c0b5e9b1a16280a0b31337290bb1))
* mobile interval reclassify (slice 5) implementation plan ([8629024](https://github.com/mandakan/splitsmith/commit/86290242594eae66e250d0029767659642cc8bfb))
* reclassify polish ([#826](https://github.com/mandakan/splitsmith/issues/826)) implementation plan ([b5efced](https://github.com/mandakan/splitsmith/commit/b5efced525a62d27997599790c395ed309ce865e))
* triage follow-ups plan ([#823](https://github.com/mandakan/splitsmith/issues/823)) ([b45804a](https://github.com/mandakan/splitsmith/commit/b45804a82861d6cd7b628a3835c3335934608886))
* **ui:** update stale isShareView comments after lib move ([456739c](https://github.com/mandakan/splitsmith/commit/456739c4edd289ca587492a5622cb29b53f992a8))

## [0.24.0](https://github.com/mandakan/splitsmith/compare/v0.23.1...v0.24.0) (2026-08-11)


### Features

* **agent:** GPU agent image (NVENC + CUDA) for NVIDIA self-hosted hosts ([#796](https://github.com/mandakan/splitsmith/issues/796)) ([#809](https://github.com/mandakan/splitsmith/issues/809)) ([6db7092](https://github.com/mandakan/splitsmith/commit/6db70923680612abcc8b4238e37d242af90c1f50))
* **agent:** native (no-Docker) GPU agent for WSL2, zero env setup ([#796](https://github.com/mandakan/splitsmith/issues/796)) ([#810](https://github.com/mandakan/splitsmith/issues/810)) ([fa78737](https://github.com/mandakan/splitsmith/commit/fa78737d82364308cbbc97d25da75d7141778cfd))
* **agent:** opportunistic NVENC audit encoding + GPU capability advertisement ([#796](https://github.com/mandakan/splitsmith/issues/796)) ([#806](https://github.com/mandakan/splitsmith/issues/806)) ([5c233b2](https://github.com/mandakan/splitsmith/commit/5c233b210a423c1246aab9b4ad26f187d5501f1e))
* **db:** add retry for failed jobs in the postgres job backend ([f66017c](https://github.com/mandakan/splitsmith/commit/f66017c9447c4b57b3ba05b71762cb12a199b888))
* **db:** persist wire submit args on compute_jobs for retry ([b7c315a](https://github.com/mandakan/splitsmith/commit/b7c315adc9c721445852487bb3525237a93dd6aa))
* **ensemble:** CUDA execution provider for ONNX inference, opportunistic ([#796](https://github.com/mandakan/splitsmith/issues/796)) ([#808](https://github.com/mandakan/splitsmith/issues/808)) ([b210a69](https://github.com/mandakan/splitsmith/commit/b210a698c5b149c50a942277e66ed24b31717189))
* mobile-first jobs page with retry ([3b63306](https://github.com/mandakan/splitsmith/commit/3b633064ff9fddc642b0506eb741eaa320c701ca))
* retry endpoint for failed jobs ([dc9d38f](https://github.com/mandakan/splitsmith/commit/dc9d38ffc2231eee211576f866720f2a230d38a2))
* retry for failed jobs in the in-memory job registry ([62f5cda](https://github.com/mandakan/splitsmith/commit/62f5cdafe1cd7555050067d29954166a1408d803))
* **sync:** bidirectional pull-merge-push desktop sync ([6ab7180](https://github.com/mandakan/splitsmith/commit/6ab7180eed866d7de1ac79b6c68acfc9b493c048))
* **sync:** hosted doc manifest + GET routes, version-guarded PUTs ([60646da](https://github.com/mandakan/splitsmith/commit/60646dacfb4eb64e2577898ba37f83923fe7ae05))
* **sync:** pull planning via manifest version diff ([a3d2651](https://github.com/mandakan/splitsmith/commit/a3d265171a12216fff963df374ea2cc25a9151b2))
* **sync:** pull-merge-push orchestration with bounded conflict retry ([3714d6e](https://github.com/mandakan/splitsmith/commit/3714d6ecaf3cca13a8413228185aad367234b448))
* **sync:** pure three-way merge engine with conflict matrix ([87bcb3f](https://github.com/mandakan/splitsmith/commit/87bcb3f0632acc5890ad4f906fb61efc2b1afc5a))
* **sync:** remote-staleness hint on sync status + SyncCard ([18809cc](https://github.com/mandakan/splitsmith/commit/18809cce8753d46a3a403b7f200ad2fea0b22f85))
* **sync:** stamp ids on the MCP shot-detect audit_events append too ([263c6ac](https://github.com/mandakan/splitsmith/commit/263c6ac00752ceebbc24bb828ec06d54151f49b7))
* **sync:** stamp unique ids on audit_events entries ([cacafac](https://github.com/mandakan/splitsmith/commit/cacafac485bc711e8f5d63ecaf7a76387f3dbb93))
* **sync:** state-doc manifest query on ProjectStateStore ([86fdc7d](https://github.com/mandakan/splitsmith/commit/86fdc7d6c8a11e058d443f85f8806c9a02e25de0))
* **sync:** sync_state v2 doc_versions + sync_base snapshot store ([7b6c96f](https://github.com/mandakan/splitsmith/commit/7b6c96fd926e6b90af02f47f5d65732afcb7b6f1))
* **ui:** job timings type and retry action in the jobs data layer ([bb75166](https://github.com/mandakan/splitsmith/commit/bb75166b811f82255f50d031c60559b4a40b16f9))
* **ui:** jobs route, nav item and failed-count badge ([be19e13](https://github.com/mandakan/splitsmith/commit/be19e1326f67da839b6b285b381a4f78efbfcfa7))
* **ui:** mobile-first jobs page with retry and phase timings ([1059506](https://github.com/mandakan/splitsmith/commit/10595061ef1c43c733e60102fc907a699b4a13a4))


### Bug Fixes

* **docker:** GPU image build must not assert runtime CUDA on a GPU-less builder ([#796](https://github.com/mandakan/splitsmith/issues/796)) ([#813](https://github.com/mandakan/splitsmith/issues/813)) ([13a7e8c](https://github.com/mandakan/splitsmith/commit/13a7e8c0bae8e8b44c641e1c7982b16193949de0))
* **docker:** pin the onnxruntime-gpu swap to the project venv ([#796](https://github.com/mandakan/splitsmith/issues/796)) ([#815](https://github.com/mandakan/splitsmith/issues/815)) ([513d4d8](https://github.com/mandakan/splitsmith/commit/513d4d8fc5d8561cefc70c108ec1e5757b9a3bd0))
* **docker:** verify GPU wheel by provider .so, not dist metadata ([#796](https://github.com/mandakan/splitsmith/issues/796)) ([#814](https://github.com/mandakan/splitsmith/issues/814)) ([daf0b10](https://github.com/mandakan/splitsmith/commit/daf0b104b90b241c88543c6ab5f104c056a911d9))
* **jobs:** make retry's acknowledged flip an atomic claim ([8b0921a](https://github.com/mandakan/splitsmith/commit/8b0921ab8ac0b6d446b230f2c536122146934024))
* **jobs:** retry rebinds the original job's match context ([7c2ef83](https://github.com/mandakan/splitsmith/commit/7c2ef832e605682d618ad0ccb0f25cdda3f509d6))
* **sync:** base snapshot path must append .json, not replace key suffix ([8e28a87](https://github.com/mandakan/splitsmith/commit/8e28a87f812e97485a421a01858c25f4eb5aa02c))
* **sync:** malformed manifest degrades status hint to unknown ([ff7963a](https://github.com/mandakan/splitsmith/commit/ff7963a5897164b9afa5d0c71a5627f4a02a9657))
* **sync:** skip pulled audit docs with no local counterpart ([972139f](https://github.com/mandakan/splitsmith/commit/972139f98f17fa7de2339f9ab4ae6593acd789dd))
* **test:** seed_mirror sends required expected_version on doc PUT ([6e62a1e](https://github.com/mandakan/splitsmith/commit/6e62a1e13efa045d0c652253879607dbad7f219c))
* **test:** seed_mirror sends required expected_version on doc PUT ([098c185](https://github.com/mandakan/splitsmith/commit/098c1850065db1315c1eea19aa129dd6787934a5))
* **ui:** address Jobs page review findings ([1e9c9af](https://github.com/mandakan/splitsmith/commit/1e9c9af4fbcd44dea187d81d6881fc667a97e772))
* **ui:** match breadcrumb labels against the match-relative path, show shooter on job cards ([f49744e](https://github.com/mandakan/splitsmith/commit/f49744e86c775fafe85694b49abf0ef5850e0d0a))


### Documentation

* bidirectional sync slice design (mobile program slice 2) ([9f4ef9f](https://github.com/mandakan/splitsmith/commit/9f4ef9fb268be5b06e380bd61ff76cff197849ac))
* bidirectional sync slice implementation plan ([0ee2ef8](https://github.com/mandakan/splitsmith/commit/0ee2ef8a28b4f6f42691ad1d1b709f73c0d209f4))
* mobile operator surfaces spec + jobs page plan ([678aa20](https://github.com/mandakan/splitsmith/commit/678aa20354fd304a5b1c4314a5ec7300f7bb5936))


### Build / CI

* **publish-image:** publish the GPU agent image under -gpu tags ([#796](https://github.com/mandakan/splitsmith/issues/796)) ([#812](https://github.com/mandakan/splitsmith/issues/812)) ([3346588](https://github.com/mandakan/splitsmith/commit/3346588d2a45ab9c90454054da6f9390e4066d33))
* **test:** warm librosa/numba JIT cache before the xdist run ([#742](https://github.com/mandakan/splitsmith/issues/742)) ([#816](https://github.com/mandakan/splitsmith/issues/816)) ([164c919](https://github.com/mandakan/splitsmith/commit/164c919a678a1dbe427a967c3518982dc220c000))

## [0.23.1](https://github.com/mandakan/splitsmith/compare/v0.23.0...v0.23.1) (2026-08-10)


### Bug Fixes

* **ui:** coach heal persist 500s on slim local installs ([#804](https://github.com/mandakan/splitsmith/issues/804)) ([e3cc8a5](https://github.com/mandakan/splitsmith/commit/e3cc8a5597009f54bb82b9590c588ec8863dc045))

## [0.23.0](https://github.com/mandakan/splitsmith/compare/v0.22.1...v0.23.0) (2026-08-10)


### Features

* **ui:** add compare leaderboard rail for cockpit layout ([3429231](https://github.com/mandakan/splitsmith/commit/342923156aff6d935f874b864f99023c65069085))
* **ui:** add fused transport + timeline dock for compare cockpit ([e718824](https://github.com/mandakan/splitsmith/commit/e718824ec046caff6476f90e0c32e45c440f0802))
* **ui:** viewport-locked cockpit layout for compare view ([1158c2f](https://github.com/mandakan/splitsmith/commit/1158c2f29881816bfb1b71a98d984658b8396528))
* **ui:** viewport-locked cockpit layout for compare view ([0e8bab5](https://github.com/mandakan/splitsmith/commit/0e8bab5f52fdc24e44f3a317edaafb5dfe639524))


### Bug Fixes

* **sync:** skip unchanged docs on push, delta like media ([7c54aca](https://github.com/mandakan/splitsmith/commit/7c54aca988b462ac5e82a145af551ee0bc5cba56))
* **sync:** skip unchanged docs on push, delta like media ([1ae0d47](https://github.com/mandakan/splitsmith/commit/1ae0d47f65b38fb0e1c89ae87a32b873e5b5a275)), closes [#797](https://github.com/mandakan/splitsmith/issues/797)
* **ui:** bound the ingest workspace height so the clip list scrolls internally ([44da0c8](https://github.com/mandakan/splitsmith/commit/44da0c80ea2fa6b1de0bd1b134c16f384fdcf3f3))
* **ui:** bound the ingest workspace height so the clip list scrolls internally ([d6483d5](https://github.com/mandakan/splitsmith/commit/d6483d5be5bdd20fb6291b1142f967b3c954e8a2))
* **ui:** compare cockpit layout polish from visual verification ([3bb6a62](https://github.com/mandakan/splitsmith/commit/3bb6a622fe730c68c17e2eab60146a4338a773ba))
* **ui:** make secondary camera beeps reviewable and fix secondary focus playback ([49d944c](https://github.com/mandakan/splitsmith/commit/49d944ca25c73691ce470f1e96566a2398eff973))
* **ui:** scope share frame viewport lock to md+ viewports ([ee1b675](https://github.com/mandakan/splitsmith/commit/ee1b675ae565d8b7d7ada5cec2e920ba24c28988))
* **ui:** secondary camera beep review + trimmed-secondary focus playback ([2515e0d](https://github.com/mandakan/splitsmith/commit/2515e0d302d9e363d97fb3a893fbe918ea246410))
* **ui:** thin transport dock ruler ticks on long stages ([ac3aade](https://github.com/mandakan/splitsmith/commit/ac3aade1ab2ffe984bb31bdecd326528dc58dcfb))


### Refactors

* **ui:** pin share frame to viewport with scrolling middle region ([e111b2e](https://github.com/mandakan/splitsmith/commit/e111b2ec0fa443c889dfaae66c71e53b7d96a74c))


### Documentation

* implementation plan for compare cockpit layout ([1195ad1](https://github.com/mandakan/splitsmith/commit/1195ad1edf47a00713f3e2956ef613ff69f92bc3))

## [0.22.1](https://github.com/mandakan/splitsmith/compare/v0.22.0...v0.22.1) (2026-08-10)


### Bug Fixes

* **sync:** register pushed matches in the hosted picker ([4317948](https://github.com/mandakan/splitsmith/commit/4317948728da70e1881e5d53e016db42477fb008))
* **sync:** register pushed matches in the hosted picker ([eb6d2f8](https://github.com/mandakan/splitsmith/commit/eb6d2f8a95eca6268921cb7e1a8b47edbd83da50))
* **ui:** share pages skip the doomed /api/me fetch ([91558db](https://github.com/mandakan/splitsmith/commit/91558db6257e595c07f473fff3a9605f8278f6fb))
* **ui:** share pages skip the doomed /api/me fetch ([04ee5b8](https://github.com/mandakan/splitsmith/commit/04ee5b8985dc8467d8104ef421eea9f6f60e6e04))

## [0.22.0](https://github.com/mandakan/splitsmith/compare/v0.21.0...v0.22.0) (2026-08-10)


### Features

* **compare:** log max observed sync drift per playback session ([ff98292](https://github.com/mandakan/splitsmith/commit/ff9829227159ff3a4a6a39f4f9ecdabe554450ec))
* **compare:** resolve trims through storage, expose logical video_ref ([e486d72](https://github.com/mandakan/splitsmith/commit/e486d7216e2517c48efbbf2a32cd96c6a7f37089))
* **compare:** stream fallback takes logical refs, serves hosted via presign ([baa27d2](https://github.com/mandakan/splitsmith/commit/baa27d24f90937ec00bc74d4a635c1eb266d84bd))
* **overlay:** give single-shooter exports the sprite engine and shared clock ([#758](https://github.com/mandakan/splitsmith/issues/758)) ([ea3565e](https://github.com/mandakan/splitsmith/commit/ea3565ed514ace21282e260d950732a8b30284d2))
* **share:** allowlist stage compare + ref streaming, strip coach notes for viewers ([1a88efa](https://github.com/mandakan/splitsmith/commit/1a88efaf32875f2d9aae00edf5703794d1a3309f))
* **share:** compare view behind share links ([#700](https://github.com/mandakan/splitsmith/issues/700) MVP) ([1cf9bbd](https://github.com/mandakan/splitsmith/commit/1cf9bbd599b838cdb07a2989ca2d26ad7bac2c33))
* **share:** Open Graph preview images for share links ([#786](https://github.com/mandakan/splitsmith/issues/786)) ([4f032d9](https://github.com/mandakan/splitsmith/commit/4f032d9bef6f3b0243c6db8519c54c5c33a3bf6e))
* **ui:** compare view behind share links - desktop-only, read-only ([43875a9](https://github.com/mandakan/splitsmith/commit/43875a9e5a4d86f89215312deead10663b361c62))


### Bug Fixes

* align unclassified split-stat fallback with the auto-classifier ([#776](https://github.com/mandakan/splitsmith/issues/776)) ([abdeba2](https://github.com/mandakan/splitsmith/commit/abdeba2e9cb98f08b95ebf67404eca484c1fa137))
* audited stages are always fully classified ([#775](https://github.com/mandakan/splitsmith/issues/775)) ([6d963b6](https://github.com/mandakan/splitsmith/commit/6d963b6aa91143c6c93d090532daa24d0fb43733))
* classify intervals on audit save so audited stages are fully classified ([#775](https://github.com/mandakan/splitsmith/issues/775)) ([daf0ce6](https://github.com/mandakan/splitsmith/commit/daf0ce697e45bbeb2fe2eb0f15bca6832ee1036f))
* coach GET backfills interval classes on legacy docs, in-memory for share reads ([#775](https://github.com/mandakan/splitsmith/issues/775)) ([adbcdce](https://github.com/mandakan/splitsmith/commit/adbcdce855b4750e19373a613fbe091c3ec6bb62))
* **compare:** carry interval classes on the stage compare payload ([4d119c5](https://github.com/mandakan/splitsmith/commit/4d119c522a5b63527cf8d792c9595cc82bb2f100))
* **compare:** compose summary stills at the grid's composed size ([a1eb917](https://github.com/mandakan/splitsmith/commit/a1eb917ec6c854b9f8f3984153070a492e9c2908))
* **compare:** compose summary stills at the grid's composed size ([#691](https://github.com/mandakan/splitsmith/issues/691)) ([45d79a2](https://github.com/mandakan/splitsmith/commit/45d79a28b4bef93988b26ded892bd51a179278c5))
* **compare:** RankingTable follows the unified split rule ([e45172b](https://github.com/mandakan/splitsmith/commit/e45172b92f6a682e6d0c45f652f86131b4d61395))
* **exports:** one function names a stage's files, so readers stop missing them ([#768](https://github.com/mandakan/splitsmith/issues/768)) ([b2edbc4](https://github.com/mandakan/splitsmith/commit/b2edbc4bc25c7329733dd91344b9f0dc48639029))
* heal partial classification in overlay loader and clear_class patch, harden backfill guard ([#775](https://github.com/mandakan/splitsmith/issues/775)) ([6038eaf](https://github.com/mandakan/splitsmith/commit/6038eafd1f61ad98ef0fc5cd39373b422f1a5dac))
* **overlay:** resolve the auto codec through the injected probe runner ([#770](https://github.com/mandakan/splitsmith/issues/770)) ([0a3a031](https://github.com/mandakan/splitsmith/commit/0a3a0313a5937cfc3876f154a63550acf970c709))
* split statistics count only split-classed intervals, page shows the draw ([#774](https://github.com/mandakan/splitsmith/issues/774)) ([5e53846](https://github.com/mandakan/splitsmith/commit/5e538466415aac466f6ce0649c8af4e771336ac8)), closes [#772](https://github.com/mandakan/splitsmith/issues/772)
* **ui:** add splitsFromTimeline pairing gaps with interval classes ([374abb1](https://github.com/mandakan/splitsmith/commit/374abb194c44fd8006a2737cc921e118917d8fff))
* **ui:** compose Lab fixture slugs the way the backend reads them ([#771](https://github.com/mandakan/splitsmith/issues/771)) ([f6ea18e](https://github.com/mandakan/splitsmith/commit/f6ea18ebe4f875237c22deb32f6f9d7a476ecd80))
* **ui:** global bar and account chips fit a phone ([#733](https://github.com/mandakan/splitsmith/issues/733)) ([#790](https://github.com/mandakan/splitsmith/issues/790)) ([4ddce6f](https://github.com/mandakan/splitsmith/commit/4ddce6f35267ff82a19090c28993e64ecd2eff64))
* **ui:** hide operator-only Export FCPXML button and use neutral banner copy on share views ([5c491b7](https://github.com/mandakan/splitsmith/commit/5c491b7d66391ca6e69b59a337ae77791a80a91c))
* **ui:** offer the overlay codecs the backend actually accepts ([#765](https://github.com/mandakan/splitsmith/issues/765)) ([0f64819](https://github.com/mandakan/splitsmith/commit/0f6481999e069947197ccf61478761a9026f668a)), closes [#761](https://github.com/mandakan/splitsmith/issues/761)
* **ui:** RankingTable follows the unified split rule, adds Draw ([a6bdb44](https://github.com/mandakan/splitsmith/commit/a6bdb44fea58a2960c39170c7ba45a10c929ea9a))


### Performance

* **overlay:** key the ffmpeg capability probe on the font's bytes ([#764](https://github.com/mandakan/splitsmith/issues/764)) ([ed3a7d5](https://github.com/mandakan/splitsmith/commit/ed3a7d5f191d0ad462e4af80c19597587d3d47c9)), closes [#762](https://github.com/mandakan/splitsmith/issues/762)


### Refactors

* **coach:** one heal_unclassified guard for all four surfaces ([#789](https://github.com/mandakan/splitsmith/issues/789)) ([5e6884f](https://github.com/mandakan/splitsmith/commit/5e6884fc0df90331920ad4fa07b036572c633bec)), closes [#780](https://github.com/mandakan/splitsmith/issues/780)
* **compare:** move audit reading into a core module and cut the cycle ([#767](https://github.com/mandakan/splitsmith/issues/767)) ([60e1cfe](https://github.com/mandakan/splitsmith/commit/60e1cfe79160df28f5ec23caade5fd20cdb4d7c0)), closes [#760](https://github.com/mandakan/splitsmith/issues/760)
* **overlay:** remove the PIL text machinery nothing calls any more ([#766](https://github.com/mandakan/splitsmith/issues/766)) ([c0c09b1](https://github.com/mandakan/splitsmith/commit/c0c09b13031ddaaa9acc48e73f0cf981459210f9)), closes [#759](https://github.com/mandakan/splitsmith/issues/759)
* **project:** the match-project model is core, not part of the web UI ([#769](https://github.com/mandakan/splitsmith/issues/769)) ([21487e6](https://github.com/mandakan/splitsmith/commit/21487e603fb832472b42961dc96f8cb1b88036af))
* **ui:** drop Coach mount-time auto-reclassify, backend guarantees classified stages ([#775](https://github.com/mandakan/splitsmith/issues/775)) ([e4807a3](https://github.com/mandakan/splitsmith/commit/e4807a322ce283001bf56b90347e7b1b124034b9))


### Documentation

* **compare:** correct still-size wording after the composed-size fix ([#691](https://github.com/mandakan/splitsmith/issues/691)) ([38beea2](https://github.com/mandakan/splitsmith/commit/38beea294ccde47676a9a8582a8fb86bff536ef1))
* design for [#781](https://github.com/mandakan/splitsmith/issues/781) (RankingTable unified splits) ([37784dc](https://github.com/mandakan/splitsmith/commit/37784dc4a0e4ec884fc32a86069ce6d6b2be9908))
* design for the [#700](https://github.com/mandakan/splitsmith/issues/700) compare share MVP ([76fea29](https://github.com/mandakan/splitsmith/commit/76fea29ea619e473d280a909b803cc7fb660aba7))
* design spec for [#775](https://github.com/mandakan/splitsmith/issues/775) classify-on-audit-save ([a3bfb19](https://github.com/mandakan/splitsmith/commit/a3bfb19f102c7284dc66ddfb9f9cdea83c5810dc))
* implementation plan for [#775](https://github.com/mandakan/splitsmith/issues/775) classify-on-audit-save ([fe529cd](https://github.com/mandakan/splitsmith/commit/fe529cdbecf584aa886d4304cee1bc39d4c4f2a5))
* implementation plan for [#781](https://github.com/mandakan/splitsmith/issues/781); spec aligned with StageStats reality ([590ca22](https://github.com/mandakan/splitsmith/commit/590ca224654e88f53333329a153e61ac5140c2ff))
* implementation plan for the [#700](https://github.com/mandakan/splitsmith/issues/700) compare share MVP ([0e352ed](https://github.com/mandakan/splitsmith/commit/0e352edfa7d934eb8f45527acf28eff555154767))
* **overlay:** kickoff for the four [#684](https://github.com/mandakan/splitsmith/issues/684) follow-ups ([#763](https://github.com/mandakan/splitsmith/issues/763)) ([4dcf56a](https://github.com/mandakan/splitsmith/commit/4dcf56a9da85afc8ad60620ce1ab21afe2a06c77))
* plan for composing summary stills at the composed grid size ([#691](https://github.com/mandakan/splitsmith/issues/691)) ([bf5abaf](https://github.com/mandakan/splitsmith/commit/bf5abaf0e78a6582cdfd9edd7fbd9ff68e2811dc))
* state the [#775](https://github.com/mandakan/splitsmith/issues/775) full-classification invariant at both statistic_splits mirrors ([24e05a4](https://github.com/mandakan/splitsmith/commit/24e05a4209daa598a8d7072c230d9b2422b39429))

## [0.21.0](https://github.com/mandakan/splitsmith/compare/v0.20.1...v0.21.0) (2026-08-08)


### Features

* browser-assisted desktop auth ([#719](https://github.com/mandakan/splitsmith/issues/719)) ([0facc1a](https://github.com/mandakan/splitsmith/commit/0facc1ae071a91c1a0bfcdcd3745b997927032cb))
* **compare:** show each tile's stage summary from its own footage end ([#744](https://github.com/mandakan/splitsmith/issues/744)) ([49321f8](https://github.com/mandakan/splitsmith/commit/49321f8aa74cfafa6c49e5c376980c59f983528d))
* **ui:** add depth-counted file-drag tracking util ([ce0daf7](https://github.com/mandakan/splitsmith/commit/ce0daf75443eabe935cdae437d97c1c6307c5c8f))
* **ui:** add-videos UX rework - mode-gated drops + single-scroll folder picker ([19b310c](https://github.com/mandakan/splitsmith/commit/19b310ca474ac8573ddfee94789868cfb1eb2c61))
* **ui:** expose deployment-mode resolution state from useDeploymentMode ([45f50e2](https://github.com/mandakan/splitsmith/commit/45f50e23942e3cfc9c71f02ae0a0f1fc3453962f))
* **ui:** guard the SPA against unhandled file drops ([7b862eb](https://github.com/mandakan/splitsmith/commit/7b862eb460b88d85174f45b30cb72dcd441b7cb9))
* **ui:** mode-gate the ingest empty state and add hosted full-page drop ([3bddaec](https://github.com/mandakan/splitsmith/commit/3bddaecb8e465bacc072d5c4063d8d52d3e9c139))
* **ui:** rewrite FolderPicker as a single-scroll picker dialog ([4f321e3](https://github.com/mandakan/splitsmith/commit/4f321e37c635e881304bcde326cbb76cfb0c6db7))


### Bug Fixes

* **ui:** clear hosted drop overlay on modal drops, storage toggle a11y, polish ([bc80ffc](https://github.com/mandakan/splitsmith/commit/bc80ffc8546a184817bc8d499743d8ad88089d9e))
* **ui:** decrement drag depth unconditionally on dragleave ([39be313](https://github.com/mandakan/splitsmith/commit/39be31334d55682f252fcc053c296062a485667f))
* **ui:** folder picker escape scoping, error gating, busy announcements ([fdeadaf](https://github.com/mandakan/splitsmith/commit/fdeadafa37477df3d25d1be9557aa78828e97f82))
* **ui:** migrate HostedAccountChip to resolved deployment-mode state ([aa8bf3b](https://github.com/mandakan/splitsmith/commit/aa8bf3bad958a0a624c1902e903c5beae90a88cf))


### Refactors

* **ui:** extract HostedUploadModal with depth-counted dropzone ([0757d99](https://github.com/mandakan/splitsmith/commit/0757d993ab4cdf27591cd222d1b7f5e3f4f75466))
* **ui:** one-shot local add-footage, drop queue and picker facades ([f848a02](https://github.com/mandakan/splitsmith/commit/f848a025e6471c1cffa6d9a3ee17a147d453c245))
* **ui:** single-dash comments in HostedUploadModal ([0147e48](https://github.com/mandakan/splitsmith/commit/0147e481f7c26e1c159a0ccd3d6abb09753873f7))
* **ui:** sweep stale add-footage references and comments ([543362d](https://github.com/mandakan/splitsmith/commit/543362df085acc65315af1b40aed6d7d86f381e2))


### Documentation

* add-videos UX rework design (mode-gated drops, single-scroll picker) ([d746d48](https://github.com/mandakan/splitsmith/commit/d746d48b57589832be3b06bd85a00494fd83b1e3))
* add-videos UX rework implementation plan ([57f1caa](https://github.com/mandakan/splitsmith/commit/57f1caafeea2afd0d7adf9e4ab9f516bf4e47115))
* keep empty-looking folder picks valid for add-footage (recursive scan) ([eb8aaa0](https://github.com/mandakan/splitsmith/commit/eb8aaa01ed8c530f58d1237763571e26f44f65c2))

## [0.20.1](https://github.com/mandakan/splitsmith/compare/v0.20.0...v0.20.1) (2026-08-08)


### Build / CI

* **deps:** batch all outstanding dependabot updates ([2e2d2cd](https://github.com/mandakan/splitsmith/commit/2e2d2cdaa7751899649847b2f170d0877fc029d5))
* **deps:** batch all outstanding dependabot updates ([f716ceb](https://github.com/mandakan/splitsmith/commit/f716ceb24c1934286da0e182c72d24bef46f9d4e))

## [0.20.0](https://github.com/mandakan/splitsmith/compare/v0.19.0...v0.20.0) (2026-08-08)


### Features

* **ui:** share results full width on mobile, empty-stage collapse + hit counts ([#730](https://github.com/mandakan/splitsmith/issues/730)) ([81b5752](https://github.com/mandakan/splitsmith/commit/81b5752f7cb969db9572371bc9e8379729370f35))


### Documentation

* kickoff for [#719](https://github.com/mandakan/splitsmith/issues/719), with what moved under the spec since it was written ([#729](https://github.com/mandakan/splitsmith/issues/729)) ([e4c2552](https://github.com/mandakan/splitsmith/commit/e4c2552ce8db9491358c07aab064e0177ad4ce71))
* record the RootLayout refactor in the 0.19.0 changelog ([#727](https://github.com/mandakan/splitsmith/issues/727)) ([0d95088](https://github.com/mandakan/splitsmith/commit/0d95088178d2631d6d8a4573a8d767a29010b9a8))

## [0.19.0](https://github.com/mandakan/splitsmith/compare/v0.18.0...v0.19.0) (2026-08-08)


### Features

* **ui:** brand the public share surface + document share links ([#722](https://github.com/mandakan/splitsmith/issues/722)) ([ba81b4e](https://github.com/mandakan/splitsmith/commit/ba81b4ed740d746819707c202328896c34d41506))


### Refactors

* **ui:** a RootLayout that owns global chrome ([#550](https://github.com/mandakan/splitsmith/issues/550)) ([#724](https://github.com/mandakan/splitsmith/issues/724)) ([be602ae](https://github.com/mandakan/splitsmith/commit/be602ae))


### Documentation

* design for browser-assisted desktop auth ([#719](https://github.com/mandakan/splitsmith/issues/719)) ([#726](https://github.com/mandakan/splitsmith/issues/726)) ([8699f9b](https://github.com/mandakan/splitsmith/commit/8699f9bfd7198349dbe4bfe84a016b5e6bbd6077))

## [0.18.0](https://github.com/mandakan/splitsmith/compare/v0.17.0...v0.18.0) (2026-08-07)


### Features

* **ui:** share view polish - row affordance, back link, shooter switcher, timer freeze ([#720](https://github.com/mandakan/splitsmith/issues/720)) ([1464041](https://github.com/mandakan/splitsmith/commit/1464041a51bb61c2a4fe58e87fd5ff0605a4da7d))

## [0.17.0](https://github.com/mandakan/splitsmith/compare/v0.16.0...v0.17.0) (2026-08-07)


### Features

* **sync:** concurrent part PUTs in upload_media ([#713](https://github.com/mandakan/splitsmith/issues/713)) ([#715](https://github.com/mandakan/splitsmith/issues/715)) ([34f243e](https://github.com/mandakan/splitsmith/commit/34f243ec8b0d6185c1cb331c2c87e97229cda06d))
* **sync:** desktop-to-hosted match push MVP ([#631](https://github.com/mandakan/splitsmith/issues/631)) ([#707](https://github.com/mandakan/splitsmith/issues/707)) ([379c545](https://github.com/mandakan/splitsmith/commit/379c5454a4b3e749e729ee04dfde26af936a3570))
* **sync:** phase timings + per-item upload metrics on push ([#631](https://github.com/mandakan/splitsmith/issues/631)) ([#710](https://github.com/mandakan/splitsmith/issues/710)) ([ae7edea](https://github.com/mandakan/splitsmith/commit/ae7edea7f702e0af4d05cc0c3a2f11c4c546c6c3))


### Bug Fixes

* **hosted:** magic-link log line reaches Railway with an empty message ([#711](https://github.com/mandakan/splitsmith/issues/711)) ([#714](https://github.com/mandakan/splitsmith/issues/714)) ([765bc58](https://github.com/mandakan/splitsmith/commit/765bc589f0850842652957b431d4ade2a82e995c))
* **sync:** HostedSyncClient owns the /api/sync prefix; base_url is the bare origin ([#712](https://github.com/mandakan/splitsmith/issues/712)) ([c347053](https://github.com/mandakan/splitsmith/commit/c3470533b43be17bfac43a1d65adbdbe499fb11e))
* **ui:** deselect the pre-selection race in the MatchExport stage test ([#718](https://github.com/mandakan/splitsmith/issues/718)) ([de25775](https://github.com/mandakan/splitsmith/commit/de25775d64dd83a41731bd134f936b9b241ac12a))


### Documentation

* **observability:** correct the [#711](https://github.com/mandakan/splitsmith/issues/711) comments after the live post-deploy check ([#717](https://github.com/mandakan/splitsmith/issues/717)) ([b4b26d6](https://github.com/mandakan/splitsmith/commit/b4b26d66c3a415d5e54280ca14661c5ca43e3785))
* **overlay:** kickoff for [#684](https://github.com/mandakan/splitsmith/issues/684), with the issue's stale premises corrected ([#709](https://github.com/mandakan/splitsmith/issues/709)) ([276aad5](https://github.com/mandakan/splitsmith/commit/276aad5ecc92868f97b345ebf30ad3c1343cf573))
* **testing:** document -n0 for multi-file pytest -m docker runs ([#716](https://github.com/mandakan/splitsmith/issues/716)) ([d9e054d](https://github.com/mandakan/splitsmith/commit/d9e054dbd6e383424a175996c2763216968e06d7))

## [0.16.0](https://github.com/mandakan/splitsmith/compare/v0.15.0...v0.16.0) (2026-08-07)


### Features

* **compare:** burn an opt-in splits overlay into the grid MP4 ([#677](https://github.com/mandakan/splitsmith/issues/677)) ([ef51e06](https://github.com/mandakan/splitsmith/commit/ef51e0635ece6a76f084e4cb3c99fea09ad2e89a))
* **compare:** hold a frozen stage summary at the end of each stage ([#687](https://github.com/mandakan/splitsmith/issues/687)) ([3566c54](https://github.com/mandakan/splitsmith/commit/3566c54f5e1233668c3873384eadd09293d1fa5e))
* **compare:** render the multi-shooter grid directly to MP4 (phase 0) ([#674](https://github.com/mandakan/splitsmith/issues/674)) ([2e0370e](https://github.com/mandakan/splitsmith/commit/2e0370e11fd2869277aaa57accd87e45a6f51fda))
* **compare:** ship a merged audio track as the grid's default ([#675](https://github.com/mandakan/splitsmith/issues/675)) ([b24f71f](https://github.com/mandakan/splitsmith/commit/b24f71f82b309d099fd981f0923de5a0d57fb7ab))
* **ensemble:** export voters C and E to ONNX, drop the sklearn pickle coupling ([#649](https://github.com/mandakan/splitsmith/issues/649)) ([#661](https://github.com/mandakan/splitsmith/issues/661)) ([b472172](https://github.com/mandakan/splitsmith/commit/b472172d445115c8231383e3f2130ab6f20bba60))
* **ui:** queue-level upload progress with an ETA ([#556](https://github.com/mandakan/splitsmith/issues/556)) ([#657](https://github.com/mandakan/splitsmith/issues/657)) ([84b1d4e](https://github.com/mandakan/splitsmith/commit/84b1d4e2f5c244c9f01697b20505f3b892646c10))


### Bug Fixes

* **audit:** stop a focused rejected marker from force-showing the whole rejected layer ([#685](https://github.com/mandakan/splitsmith/issues/685)) ([67416dc](https://github.com/mandakan/splitsmith/commit/67416dc73cf988f04361bbc63f74b1bb966c1315)), closes [#666](https://github.com/mandakan/splitsmith/issues/666)
* **compare:** pre-flight the overlay's ffmpeg, and remove the live delta strip ([#678](https://github.com/mandakan/splitsmith/issues/678)) ([277acf5](https://github.com/mandakan/splitsmith/commit/277acf505a89e24267d95fb5f234985213680b0a))
* **jobs:** jobs carry shooter identity, so one shooter's detection no longer blocks another's ([#688](https://github.com/mandakan/splitsmith/issues/688)) ([bfd804f](https://github.com/mandakan/splitsmith/commit/bfd804f0a10cae72f11270245f6b2ecaf3dff564))
* **jobs:** journal the local job queue so a killed app re-enqueues it on restart ([#665](https://github.com/mandakan/splitsmith/issues/665)) ([#694](https://github.com/mandakan/splitsmith/issues/694)) ([cf709bc](https://github.com/mandakan/splitsmith/commit/cf709bce6c4efec52d6105bd968c038111424b6d))
* **trim:** rebuild missing trim caches for every angle, not just the primary ([#351](https://github.com/mandakan/splitsmith/issues/351)) ([#655](https://github.com/mandakan/splitsmith/issues/655)) ([f105677](https://github.com/mandakan/splitsmith/commit/f105677da36f7a0d9a8847b6a31f1effe4040514))
* **ui:** dedup failed-shooter errors and stop rendering raw API bodies ([#660](https://github.com/mandakan/splitsmith/issues/660)) ([5c947ef](https://github.com/mandakan/splitsmith/commit/5c947ef653410ca6c3eb60389fe06113de7d1b4b)), closes [#651](https://github.com/mandakan/splitsmith/issues/651)
* **ui:** refresh sidebar stage status when a background job finishes ([#663](https://github.com/mandakan/splitsmith/issues/663)) ([#697](https://github.com/mandakan/splitsmith/issues/697)) ([710a674](https://github.com/mandakan/splitsmith/commit/710a674c7e69feadd10ad16f919b8bcb525f07e6))


### Performance

* **ui:** read the calibration directly for /api/calibrated-camera-models ([#667](https://github.com/mandakan/splitsmith/issues/667)) ([#669](https://github.com/mandakan/splitsmith/issues/669)) ([9aed108](https://github.com/mandakan/splitsmith/commit/9aed108bbf8b1e1b45fc5a9b1e3e8e75109f3867))


### Refactors

* **hosted:** derive raw-video ownership in one place ([#562](https://github.com/mandakan/splitsmith/issues/562)) ([#659](https://github.com/mandakan/splitsmith/issues/659)) ([ecd01ac](https://github.com/mandakan/splitsmith/commit/ecd01ac966f9c24b450d1cc71d50aca7b4dac40c))
* **overlay:** a composition seam, a box engine, and a summary built around splits ([#683](https://github.com/mandakan/splitsmith/issues/683)) ([#703](https://github.com/mandakan/splitsmith/issues/703)) ([70a118d](https://github.com/mandakan/splitsmith/commit/70a118d1eb03b22049f9ee69b1105c706c1aa27a))
* **overlay:** the live sprites go through the box engine too ([#693](https://github.com/mandakan/splitsmith/issues/693)) ([#706](https://github.com/mandakan/splitsmith/issues/706)) ([46b568a](https://github.com/mandakan/splitsmith/commit/46b568a0daceb40d5d8af5bce31e399104c9796e))


### Documentation

* amend milestone B for the summary ranking and the clock bleed ([b6732de](https://github.com/mandakan/splitsmith/commit/b6732ded018cf27f36689b4ce4dc5a382c87805d))
* kickoff for the compare-grid stage summary hold (milestone B) ([ec32be2](https://github.com/mandakan/splitsmith/commit/ec32be28758624e1d4602c4349524c34b8fc46ca))
* kickoff for the honest fixture and render-frames tool ([#682](https://github.com/mandakan/splitsmith/issues/682)) ([ea8dcf3](https://github.com/mandakan/splitsmith/commit/ea8dcf3e8e46f9f47f7c602daa3ea599a2948bb6))
* kickoff for the overlay composition seam ([#683](https://github.com/mandakan/splitsmith/issues/683)) ([1856704](https://github.com/mandakan/splitsmith/commit/1856704d859b39455ae6e3cfbdf4a401a20bd312))
* **overlay:** the design docstrings now cite a file that exists ([#704](https://github.com/mandakan/splitsmith/issues/704)) ([7fb4089](https://github.com/mandakan/splitsmith/commit/7fb40896b5a3cc5abd82b47f97b815ec2ca18c98))
* phase 1 kickoff for the compare-grid splits overlay ([d5ad724](https://github.com/mandakan/splitsmith/commit/d5ad72492e9b6b4810317e5f4c05bdaa784cb20f))
* spec how the live overlay and the stage summary share the frame ([0604426](https://github.com/mandakan/splitsmith/commit/0604426cc04167083920c0e0e119fab93b60367f))


### Build / CI

* install ffmpeg and fail the build when integration tests skip ([#670](https://github.com/mandakan/splitsmith/issues/670)) ([#671](https://github.com/mandakan/splitsmith/issues/671)) ([81d6862](https://github.com/mandakan/splitsmith/commit/81d68627014b6c3479349b7b48df9055f8319e21))
* validate the SPA and the wheel on every PR ([#647](https://github.com/mandakan/splitsmith/issues/647)) ([#658](https://github.com/mandakan/splitsmith/issues/658)) ([e3b0230](https://github.com/mandakan/splitsmith/commit/e3b0230e9eb00552a07c341440e7c69dbcaf4df8))

## [0.15.0](https://github.com/mandakan/splitsmith/compare/v0.14.1...v0.15.0) (2026-08-03)


### Features

* **ui:** stage-list editor in the SPA ([#652](https://github.com/mandakan/splitsmith/issues/652)) ([47896cd](https://github.com/mandakan/splitsmith/commit/47896cd0acfee777ab35a9fa2404b0a1ba455dfa))

## [0.14.1](https://github.com/mandakan/splitsmith/compare/v0.14.0...v0.14.1) (2026-08-03)


### Bug Fixes

* **deps:** pin scikit-learn &lt;1.9 so the ensemble artifacts load ([#648](https://github.com/mandakan/splitsmith/issues/648)) ([d9fa707](https://github.com/mandakan/splitsmith/commit/d9fa707e97cf803aae0d41e133622c46e7e6a2dd))

## [0.14.0](https://github.com/mandakan/splitsmith/compare/v0.13.1...v0.14.0) (2026-08-03)


### Bug Fixes

* **packaging:** ship the built SPA in the wheel ([#643](https://github.com/mandakan/splitsmith/issues/643)) ([393942a](https://github.com/mandakan/splitsmith/commit/393942af97248476d55d1d7e880a958467a2b437)), closes [#642](https://github.com/mandakan/splitsmith/issues/642)

## [0.13.1](https://github.com/mandakan/splitsmith/compare/v0.13.0...v0.13.1) (2026-08-03)


### Bug Fixes

* **deploy:** retry the startup migration's DB connect ([#559](https://github.com/mandakan/splitsmith/issues/559)) ([#635](https://github.com/mandakan/splitsmith/issues/635)) ([58b20fa](https://github.com/mandakan/splitsmith/commit/58b20faa82a98bc1b32de7daf4ae9224551dcf69))
* **hosted:** five more preflights downloaded raw sources to check existence ([#638](https://github.com/mandakan/splitsmith/issues/638)) ([#640](https://github.com/mandakan/splitsmith/issues/640)) ([c5d2dbd](https://github.com/mandakan/splitsmith/commit/c5d2dbd45a9e12c5720693214d589bed09a489a6))
* **hosted:** three preflights downloaded raw sources to check existence ([#637](https://github.com/mandakan/splitsmith/issues/637)) ([#639](https://github.com/mandakan/splitsmith/issues/639)) ([8b35747](https://github.com/mandakan/splitsmith/commit/8b357475885ba2a9b05fd860ec6ddbb19abcfdb5))


### Documentation

* **ui:** correct stale HostedUploadSurface docstring ([#523](https://github.com/mandakan/splitsmith/issues/523)) ([#633](https://github.com/mandakan/splitsmith/issues/633)) ([c1279f1](https://github.com/mandakan/splitsmith/commit/c1279f16d61adc97fe04bdd0a1f9112f5ab6bbf8))

## [0.13.0](https://github.com/mandakan/splitsmith/compare/v0.12.0...v0.13.0) (2026-08-03)


### Features

* audit-free trim export with per-shooter camera selection ([#612](https://github.com/mandakan/splitsmith/issues/612)) ([4933580](https://github.com/mandakan/splitsmith/commit/49335807911d4f25bf59b5c9645335030e70b6fa))
* **scripts:** staging magic-link minting script + /staging-login skill ([#606](https://github.com/mandakan/splitsmith/issues/606)) ([35c7c69](https://github.com/mandakan/splitsmith/commit/35c7c695749bce3e21c98e38637b80f4edf5db2b))
* **ui:** self-relative split tier labels (quick/typical/long) ([#604](https://github.com/mandakan/splitsmith/issues/604)) ([c9d58d9](https://github.com/mandakan/splitsmith/commit/c9d58d9362a968244552b8d948d7dd7e754682ef))


### Bug Fixes

* one audit precondition across every export surface ([#619](https://github.com/mandakan/splitsmith/issues/619)) ([#627](https://github.com/mandakan/splitsmith/issues/627)) ([7eb5626](https://github.com/mandakan/splitsmith/commit/7eb56264a111a53033d8b495f38e5a1c12415a42))
* one trim-eligibility rule across CLI, server and SPA ([#613](https://github.com/mandakan/splitsmith/issues/613), [#614](https://github.com/mandakan/splitsmith/issues/614)) ([#625](https://github.com/mandakan/splitsmith/issues/625)) ([1a8df09](https://github.com/mandakan/splitsmith/commit/1a8df09ca2dbb658a2340d265f35f4321b1e6363))
* surface trim-run divergence, guard camera ambiguity ([#617](https://github.com/mandakan/splitsmith/issues/617), [#618](https://github.com/mandakan/splitsmith/issues/618)) ([#626](https://github.com/mandakan/splitsmith/issues/626)) ([7b01927](https://github.com/mandakan/splitsmith/commit/7b019276f76cc1196dad4061f9c914f54a0e54f1))
* trim filename authority ([#615](https://github.com/mandakan/splitsmith/issues/615)) + honest trims-only export reporting ([#616](https://github.com/mandakan/splitsmith/issues/616)) ([#624](https://github.com/mandakan/splitsmith/issues/624)) ([6ea9dd7](https://github.com/mandakan/splitsmith/commit/6ea9dd76a005f74794da6f2b40e18f1ea45dfb74))
* **ui:** anomaly pins track waveform zoom + scroll ([#607](https://github.com/mandakan/splitsmith/issues/607)) ([c085c73](https://github.com/mandakan/splitsmith/commit/c085c73f3c40ca887ea50e6cd4f5ed79f2d53b44))
* **ui:** multi-cam per-stage export job crashed building its result ([#622](https://github.com/mandakan/splitsmith/issues/622)) ([05f5e2d](https://github.com/mandakan/splitsmith/commit/05f5e2d48b08b2618fc024c4b19c8595ed70dfe7))

## [0.12.0](https://github.com/mandakan/splitsmith/compare/v0.11.0...v0.12.0) (2026-07-08)


### Features

* **ui:** mobile results viewer -- shot ticker, fullscreen, sticky player ([#603](https://github.com/mandakan/splitsmith/issues/603)) ([041dbbf](https://github.com/mandakan/splitsmith/commit/041dbbfa26ba29338e3d095819f7d8523f47d9d9))


### Bug Fixes

* **ui:** label derived match HF + announce error banners to AT ([#601](https://github.com/mandakan/splitsmith/issues/601)) ([5710ed7](https://github.com/mandakan/splitsmith/commit/5710ed7514f545d8a7084a346c913638d7656182))

## [0.11.0](https://github.com/mandakan/splitsmith/compare/v0.10.6...v0.11.0) (2026-07-08)


### Features

* post-creation scoreboard linking + scorecard persistence (PR A) ([#599](https://github.com/mandakan/splitsmith/issues/599)) ([8311df3](https://github.com/mandakan/splitsmith/commit/8311df36223c1901d1302fc3f7e6ce22cc14cd87))
* **ui:** hide rejected shots by default with hold-to-peek ([#597](https://github.com/mandakan/splitsmith/issues/597)) ([c7bee6e](https://github.com/mandakan/splitsmith/commit/c7bee6ea59d79292d62bbb5f24068ba11c5a1369))
* **ui:** scored results view -- scorecard + splits + match totals (PR B) ([#600](https://github.com/mandakan/splitsmith/issues/600)) ([1422172](https://github.com/mandakan/splitsmith/commit/142217215cbf8c71004c747efbed60fc1dd09cc7))


### Bug Fixes

* derive stage status from state_docs in hosted mode ([#595](https://github.com/mandakan/splitsmith/issues/595)) ([6d609da](https://github.com/mandakan/splitsmith/commit/6d609da8710d489c5b402026504676448d0c0206))


### Documentation

* scoreboard linking + scored results (spec + PR A/B plans) ([#598](https://github.com/mandakan/splitsmith/issues/598)) ([b468bae](https://github.com/mandakan/splitsmith/commit/b468bae90d55e568d6f9cc0b0967856ebaf31249))

## [0.10.6](https://github.com/mandakan/splitsmith/compare/v0.10.5...v0.10.6) (2026-07-07)


### Bug Fixes

* serve audit /peaks + /audio without mirroring the full source ([#592](https://github.com/mandakan/splitsmith/issues/592)) ([#593](https://github.com/mandakan/splitsmith/issues/593)) ([8a17876](https://github.com/mandakan/splitsmith/commit/8a17876617fff458577a76e0a8ddaedcc442ec5d))

## [0.10.5](https://github.com/mandakan/splitsmith/compare/v0.10.4...v0.10.5) (2026-07-07)


### Bug Fixes

* serve preview media directly from R2 to fix slow hosted playback ([#589](https://github.com/mandakan/splitsmith/issues/589)) ([fa070cc](https://github.com/mandakan/splitsmith/commit/fa070cc91df537c13363c496de25e3fefe045df0))

## [0.10.4](https://github.com/mandakan/splitsmith/compare/v0.10.3...v0.10.4) (2026-07-07)


### Bug Fixes

* **ui:** make Space own play/pause over native video controls ([#587](https://github.com/mandakan/splitsmith/issues/587)) ([968e875](https://github.com/mandakan/splitsmith/commit/968e875c7a548d98dbddb75433f3b7bed5c63440))

## [0.10.3](https://github.com/mandakan/splitsmith/compare/v0.10.2...v0.10.3) (2026-07-07)


### Bug Fixes

* **ui:** show match name in Ingest breadcrumb instead of "..." ([#585](https://github.com/mandakan/splitsmith/issues/585)) ([fa0e80e](https://github.com/mandakan/splitsmith/commit/fa0e80e620d81dae25fe0cdb0e3d8e638e132651))
* **ui:** stop Space double-toggling a focused video player ([#586](https://github.com/mandakan/splitsmith/issues/586)) ([06dbd6e](https://github.com/mandakan/splitsmith/commit/06dbd6e215401a3f2036c788d0a8267066641701))


### Build / CI

* decouple prod deploy from the image publish ([#584](https://github.com/mandakan/splitsmith/issues/584)) ([e490fc5](https://github.com/mandakan/splitsmith/commit/e490fc5d52eb5095be76875a87a0aaf5c4a6df69))
* skip redundant :edge image build on release commits ([#582](https://github.com/mandakan/splitsmith/issues/582)) ([823dd7b](https://github.com/mandakan/splitsmith/commit/823dd7b4dbf35686cf2a1b7b6400eb00928a9c9d))

## [0.10.2](https://github.com/mandakan/splitsmith/compare/v0.10.1...v0.10.2) (2026-07-07)


### Bug Fixes

* stop blocking the event loop on stage assignment (async DB path) ([#578](https://github.com/mandakan/splitsmith/issues/578)) ([f123b33](https://github.com/mandakan/splitsmith/commit/f123b33ad9f48cd26d1a556d8afeb4fb66fd54a4))
* **ui:** drop redundant post-mutation refetches across the SPA ([#579](https://github.com/mandakan/splitsmith/issues/579)) ([571ea8c](https://github.com/mandakan/splitsmith/commit/571ea8cf06d5f5182035f9e11c0a29388ff2eab4))
* **ui:** optimistic stage assignment to kill click-to-update lag ([#576](https://github.com/mandakan/splitsmith/issues/576)) ([58640a8](https://github.com/mandakan/splitsmith/commit/58640a893836f0414bb8e2bc96660231150e59a4))

## [0.10.1](https://github.com/mandakan/splitsmith/compare/v0.10.0...v0.10.1) (2026-07-06)


### Bug Fixes

* worker priority direction so higher = preferred (matches UI copy) ([#574](https://github.com/mandakan/splitsmith/issues/574)) ([ebf28e8](https://github.com/mandakan/splitsmith/commit/ebf28e8cc09ba1df1bee04336f5e215b8c80fd7b))

## [0.10.0](https://github.com/mandakan/splitsmith/compare/v0.9.0...v0.10.0) (2026-07-06)


### Features

* log and display worker version in admin view ([#569](https://github.com/mandakan/splitsmith/issues/569)) ([d4644cc](https://github.com/mandakan/splitsmith/commit/d4644cc567aa744d1db9be5163dabe8a7fd1849e))
* **ui:** within-session background uploads ([#573](https://github.com/mandakan/splitsmith/issues/573)) ([6d53f35](https://github.com/mandakan/splitsmith/commit/6d53f35b27a683265214f9f939436c6b8ca05ad1))


### Bug Fixes

* auto-attach uploads, recover lost worker wakes ([#570](https://github.com/mandakan/splitsmith/issues/570)) ([#572](https://github.com/mandakan/splitsmith/issues/572)) ([b2abc35](https://github.com/mandakan/splitsmith/commit/b2abc35aec2a9ae7b54ce8b44d7b4699cc977ae8))

## [0.9.0](https://github.com/mandakan/splitsmith/compare/v0.8.4...v0.9.0) (2026-07-06)


### Features

* persistent LRU source cache for self-hosted worker agent ([#565](https://github.com/mandakan/splitsmith/issues/565)) ([#568](https://github.com/mandakan/splitsmith/issues/568)) ([7fe79dc](https://github.com/mandakan/splitsmith/commit/7fe79dce062849b96c7a17049c9d280a14334294))
* preview/proxy videos for uploads (fast stage-assignment streaming) ([#566](https://github.com/mandakan/splitsmith/issues/566)) ([b979d48](https://github.com/mandakan/splitsmith/commit/b979d48cdc9f50ac8ae976232d2d149bf47b2c9c))

## [0.8.4](https://github.com/mandakan/splitsmith/compare/v0.8.3...v0.8.4) (2026-07-05)


### Bug Fixes

* hosted ingest shooter scoping and video counts ([#563](https://github.com/mandakan/splitsmith/issues/563)) ([53cf27c](https://github.com/mandakan/splitsmith/commit/53cf27c5f3f087e24d148ea61e512d7d28bfd73d))

## [0.8.3](https://github.com/mandakan/splitsmith/compare/v0.8.2...v0.8.3) (2026-07-05)


### Bug Fixes

* **ui:** unfreeze hosted upload queue stuck at 0% ([#555](https://github.com/mandakan/splitsmith/issues/555)) ([2f2279c](https://github.com/mandakan/splitsmith/commit/2f2279c4baffa2d9d9aa1f9fc6dc743f29d8566f))

## [0.8.2](https://github.com/mandakan/splitsmith/compare/v0.8.1...v0.8.2) (2026-07-05)


### Bug Fixes

* **ui:** exempt /admin surfaces from the project-bind redirect ([#553](https://github.com/mandakan/splitsmith/issues/553)) ([574d334](https://github.com/mandakan/splitsmith/commit/574d334514c4751a10be1979cbbeda64c130ed74))

## [0.8.1](https://github.com/mandakan/splitsmith/compare/v0.8.0...v0.8.1) (2026-07-05)


### Bug Fixes

* **ui:** surface admin Workers link in AccountChip, not AppShell ([#551](https://github.com/mandakan/splitsmith/issues/551)) ([75837a0](https://github.com/mandakan/splitsmith/commit/75837a0939b0b6b5cb40d9280ed876c37877321e))


### Refactors

* **ui:** migrate legacy shadcn token aliases to Shot Timer tokens ([#552](https://github.com/mandakan/splitsmith/issues/552)) ([2eb4a66](https://github.com/mandakan/splitsmith/commit/2eb4a66a43094732aa5379adea71cad794df60e9))


### Build / CI

* run image publish and prod deploy automatically on release ([#548](https://github.com/mandakan/splitsmith/issues/548)) ([7044af6](https://github.com/mandakan/splitsmith/commit/7044af6703bce709c4a22e36c6931693e7f7e847))

## [0.8.0](https://github.com/mandakan/splitsmith/compare/v0.7.0...v0.8.0) (2026-07-05)


### Features

* public share links for match results (MVP) ([#541](https://github.com/mandakan/splitsmith/issues/541)) ([17ad330](https://github.com/mandakan/splitsmith/commit/17ad3301784884dbaa2419d1f867a1c082b8b1bf))
* self-hosted workers - registration, wake channel, priority dispatch ([#542](https://github.com/mandakan/splitsmith/issues/542)) ([d3fa93b](https://github.com/mandakan/splitsmith/commit/d3fa93b141d31439051cf016e7ed4ff25873da61))
* **ui:** copy-paste build/run/logs commands in worker register dialog ([#544](https://github.com/mandakan/splitsmith/issues/544)) ([31c4c5a](https://github.com/mandakan/splitsmith/commit/31c4c5ad72a15b69ef080a2c95d5d64733e4c648))


### Bug Fixes

* agent state dir /data writable by non-root container user ([#543](https://github.com/mandakan/splitsmith/issues/543)) ([8f80e2a](https://github.com/mandakan/splitsmith/commit/8f80e2af490020acdd1650f15b62af04a53188b4))
* **ui:** surface app version; drop inert help/settings buttons ([#538](https://github.com/mandakan/splitsmith/issues/538)) ([f14ecd2](https://github.com/mandakan/splitsmith/commit/f14ecd238290ddb97300d20355ca74ef4cbbaa40))


### Build / CI

* publish container image to GHCR (edge on main, semver on release) ([#545](https://github.com/mandakan/splitsmith/issues/545)) ([7b08069](https://github.com/mandakan/splitsmith/commit/7b0806973f85966d692a0f8768c5a37be07e7d9a))

## [0.7.0](https://github.com/mandakan/splitsmith/compare/v0.6.0...v0.7.0) (2026-07-04)


### Features

* **ui:** mobile results viewer - read-only match/stage playback + mobile shell ([#535](https://github.com/mandakan/splitsmith/issues/535)) ([164fd0c](https://github.com/mandakan/splitsmith/commit/164fd0cab79a6dbb51321027b7a8182f7ff00a4d))


### Bug Fixes

* **worker:** final-review hardening - awake-path net, worker gate, never-raise schedule ([#534](https://github.com/mandakan/splitsmith/issues/534)) ([1c4d861](https://github.com/mandakan/splitsmith/commit/1c4d8618206656b5a0468d3cceae4ccd020d1549))


### Build / CI

* 6-hourly wake-based worker safety net; document Railway cron incompatibility ([#533](https://github.com/mandakan/splitsmith/issues/533)) ([67979fa](https://github.com/mandakan/splitsmith/commit/67979fa9ec23b2c573506ea6e67cf7c080da9697))
* re-enable Railway auto-deploy (push -&gt; staging, release -&gt; production) ([#530](https://github.com/mandakan/splitsmith/issues/530)) ([ac99bb9](https://github.com/mandakan/splitsmith/commit/ac99bb9837f9ff4bcc2437231e0e9f6ae51e60e1))

## [0.6.0](https://github.com/mandakan/splitsmith/compare/v0.5.3...v0.6.0) (2026-07-03)


### Features

* **ingest:** two-pane master-detail redesign of Add Footage ([#513](https://github.com/mandakan/splitsmith/issues/513)) ([56e09ad](https://github.com/mandakan/splitsmith/commit/56e09ad90e8fa8838282a379be75445d1769cc13))
* **take:** multi-stage single-take videos - windowed beep detection + take overview ([#527](https://github.com/mandakan/splitsmith/issues/527)) ([bfa3be8](https://github.com/mandakan/splitsmith/commit/bfa3be80619897e4ed121477413a9995f81cb96f))
* **ui:** edit + verify camera mount/model on the ingest CameraCard ([#511](https://github.com/mandakan/splitsmith/issues/511)) ([4af81d5](https://github.com/mandakan/splitsmith/commit/4af81d51c165a7089a1a841c2f6327f5a2c7992c))
* **ui:** in-app stage reference on the ingest page ([#508](https://github.com/mandakan/splitsmith/issues/508)) ([f1a0437](https://github.com/mandakan/splitsmith/commit/f1a0437e730a781243a929f1c9b64ab643637002))
* **ui:** surface target shooter on ingest + move footage between shooters ([#510](https://github.com/mandakan/splitsmith/issues/510)) ([1ee0fb5](https://github.com/mandakan/splitsmith/commit/1ee0fb5ac369b9c4c30fba5cd784e5adb46a7ddb))


### Bug Fixes

* **audit:** waveform interaction batch - hit zones, peak-snap, region loop ([#526](https://github.com/mandakan/splitsmith/issues/526)) ([e9ccca4](https://github.com/mandakan/splitsmith/commit/e9ccca447b9a341edfc57f3be10e722cae9d9226))
* **beep:** make beep_reviewed the single source of truth + reopen confirmed beeps ([#518](https://github.com/mandakan/splitsmith/issues/518)) ([a0ac8b4](https://github.com/mandakan/splitsmith/commit/a0ac8b41969641bf9d1d72fbade672f07b9b32ff))
* **ingest:** address redesign review follow-ups ([#515](https://github.com/mandakan/splitsmith/issues/515)) ([a2de17b](https://github.com/mandakan/splitsmith/commit/a2de17b2e07a8b19bb90bc677dbc37144af223ab))
* **overview:** aggregate match dashboard instead of wrong-shooter scoping ([#517](https://github.com/mandakan/splitsmith/issues/517)) ([369a040](https://github.com/mandakan/splitsmith/commit/369a0405f721a5a45a73ac2c8e7d3a7f2994bf72))
* **ui:** clear all eslint errors, incl. pre-existing react-hooks violations ([#516](https://github.com/mandakan/splitsmith/issues/516)) ([0107a00](https://github.com/mandakan/splitsmith/commit/0107a00b1dc1d4400249a6a6ecf24b26aeebf489))
* **ui:** overlay layering architecture -- z tokens, body portals, dialog focus contract ([#519](https://github.com/mandakan/splitsmith/issues/519)) ([10d651e](https://github.com/mandakan/splitsmith/commit/10d651e0ded48eb8d36f27fa94343478c875706b))
* **ui:** remove dead first-run buttons, add phase-boundary CTAs, surface stage-time stall ([#520](https://github.com/mandakan/splitsmith/issues/520)) ([83a4de2](https://github.com/mandakan/splitsmith/commit/83a4de2728170ad31990a80dbdaf13c0f82d4188))


### Build / CI

* **deps:** re-lock with uv 0.11.25 ([#512](https://github.com/mandakan/splitsmith/issues/512)) ([3f2a726](https://github.com/mandakan/splitsmith/commit/3f2a7261d823fb332f96a257c7b8454b41c507d1))

## [0.5.3](https://github.com/mandakan/splitsmith/compare/v0.5.2...v0.5.3) (2026-06-24)


### Build / CI

* **deps:** Bump idna from 3.13 to 3.15 ([#504](https://github.com/mandakan/splitsmith/issues/504)) ([767dbe3](https://github.com/mandakan/splitsmith/commit/767dbe3928a0b4fbe3a8a603cff574c45cd7a430))
* **deps:** Bump react-router and react-router-dom ([#495](https://github.com/mandakan/splitsmith/issues/495)) ([2ffe9b5](https://github.com/mandakan/splitsmith/commit/2ffe9b563ecef887759517331d39f5615446a76a))
* **deps:** Bump urllib3 from 2.6.3 to 2.7.0 ([#505](https://github.com/mandakan/splitsmith/issues/505)) ([e8bd1ed](https://github.com/mandakan/splitsmith/commit/e8bd1edc8662fda21ab75de5bead6465005672c6))
* **deps:** clear Dependabot security alerts (Python + npm) ([#502](https://github.com/mandakan/splitsmith/issues/502)) ([8811417](https://github.com/mandakan/splitsmith/commit/881141741ad2f55a2d009c7c52cdba35b5220bb7))
* disable Railway auto-deploy on push/release ([#507](https://github.com/mandakan/splitsmith/issues/507)) ([a488383](https://github.com/mandakan/splitsmith/commit/a48838376711a0ab37407f1d19112ae259a782fa))

## [0.5.2](https://github.com/mandakan/splitsmith/compare/v0.5.1...v0.5.2) (2026-06-10)


### Bug Fixes

* **worker:** retry DB connect so a transient Neon PoolTimeout doesn't crash the drain ([#491](https://github.com/mandakan/splitsmith/issues/491)) ([22c1727](https://github.com/mandakan/splitsmith/commit/22c1727b28a704be22a6c977a615b66be0113d96))

## [0.5.1](https://github.com/mandakan/splitsmith/compare/v0.5.0...v0.5.1) (2026-06-08)


### Bug Fixes

* **worker:** size Procrastinate pool min_size=1 so cron drain survives Neon cold start ([#489](https://github.com/mandakan/splitsmith/issues/489)) ([4e8736b](https://github.com/mandakan/splitsmith/commit/4e8736b84f63ff7f498273ee277c81f55c047b31))

## [0.5.0](https://github.com/mandakan/splitsmith/compare/v0.4.0...v0.5.0) (2026-06-07)


### Features

* **saas:** hard-delete projects with full resource cleanup + confirm dialogs ([#486](https://github.com/mandakan/splitsmith/issues/486)) ([171f50f](https://github.com/mandakan/splitsmith/commit/171f50f356060fcea7d8835809eaa8e34edc6aea))
* **saas:** Tier-1 job observability -- per-phase timings, JSON logs, Sentry ([#485](https://github.com/mandakan/splitsmith/issues/485)) ([c1d19e2](https://github.com/mandakan/splitsmith/commit/c1d19e2b219bb5d6fdb6bfd964f7255bb20cbba1))
* **ui:** Ingest scan rows -- inline preview, assign feedback, role signposting ([#482](https://github.com/mandakan/splitsmith/issues/482)) ([760b574](https://github.com/mandakan/splitsmith/commit/760b5748751fdcdc2dbf2375324f40db6918c7bf))
* **ui:** resolve slug-less per-shooter URLs to the default shooter ([#479](https://github.com/mandakan/splitsmith/issues/479)) ([ff711f4](https://github.com/mandakan/splitsmith/commit/ff711f4a11c5f534c0955d3d56c45173b8b80d82))
* **worker:** add --one-shot drain mode so the DB compute can scale to zero ([#488](https://github.com/mandakan/splitsmith/issues/488)) ([1f59003](https://github.com/mandakan/splitsmith/commit/1f59003d0da63e82d798383e85297a702e19fca6))


### Bug Fixes

* **saas:** clean up shooter state_docs on removal ([#487](https://github.com/mandakan/splitsmith/issues/487)) ([fb5d80b](https://github.com/mandakan/splitsmith/commit/fb5d80bf236814c16c672689cde1f1dbbf7346c4))
* **saas:** populate match.stages on scoreboard-created matches ([#484](https://github.com/mandakan/splitsmith/issues/484)) ([fe5eb59](https://github.com/mandakan/splitsmith/commit/fe5eb59cc71f8fe3880e0ed3468c7c45ca845bbb))
* **ui:** keep the match prefix when Audit redirects to a stage ([#481](https://github.com/mandakan/splitsmith/issues/481)) ([7cf39e5](https://github.com/mandakan/splitsmith/commit/7cf39e5c53840e013a3bf42e9f9b8ca0b3e047ef))
* **ui:** make stage counts consistent across the overview ([#483](https://github.com/mandakan/splitsmith/issues/483)) ([c426909](https://github.com/mandakan/splitsmith/commit/c426909e7d00f3ad335b8d43ecb97fda8cb55938))

## [0.4.0](https://github.com/mandakan/splitsmith/compare/v0.3.0...v0.4.0) (2026-06-01)


### Features

* **auth:** introduce Auth abstraction with LoopbackAuth + GET /api/me ([#405](https://github.com/mandakan/splitsmith/issues/405)) ([a39b6ab](https://github.com/mandakan/splitsmith/commit/a39b6abf7dc27f1caa08769276a93dba414c1f1f))
* **compute:** introduce ComputeBackend abstraction with LocalComputeBackend ([#406](https://github.com/mandakan/splitsmith/issues/406)) ([17686a6](https://github.com/mandakan/splitsmith/commit/17686a653152d9070401f20b2c518439245fccb6))
* **db:** PostgresJobBackend (persistence-only) (doc 04) ([#420](https://github.com/mandakan/splitsmith/issues/420)) ([bf9b269](https://github.com/mandakan/splitsmith/commit/bf9b2695ad6001e0046cc64115c81da8e2dbef54))
* **db:** PostgresRecentProjectsStore + multi-tenant table pattern (doc 10) ([#417](https://github.com/mandakan/splitsmith/issues/417)) ([437aa3b](https://github.com/mandakan/splitsmith/commit/437aa3ba2948d7ca0c294731e02dc62d9d847114))
* **db:** PostgresScoreboardIdentityStore (doc 10) ([#419](https://github.com/mandakan/splitsmith/issues/419)) ([eb53691](https://github.com/mandakan/splitsmith/commit/eb53691903435eef0096e3c9a53f378366ac3503))
* **db:** SQLAlchemy 2.x + Alembic foundation with users table (doc 02) ([#416](https://github.com/mandakan/splitsmith/issues/416)) ([dc7f0b6](https://github.com/mandakan/splitsmith/commit/dc7f0b66d0cc9936aab263172c470e2861b1527b))
* **docker:** bake slim ONNX models into the hosted image ([#439](https://github.com/mandakan/splitsmith/issues/439)) ([dc42b78](https://github.com/mandakan/splitsmith/commit/dc42b785bb3ed14687406c9ee16a06e975d06787))
* **docker:** multi-stage slim image + hosted smoke script ([#441](https://github.com/mandakan/splitsmith/issues/441)) ([a84811f](https://github.com/mandakan/splitsmith/commit/a84811f27f489fa57622150578d725578471f8f4))
* **jobs:** introduce JobBackend Protocol (Tier 2 step 1) ([#413](https://github.com/mandakan/splitsmith/issues/413)) ([57711ac](https://github.com/mandakan/splitsmith/commit/57711ac41da4a7ee69104cfad18edb3597a93f60))
* **jobs:** kind+args dispatch + out-of-process worker (PR-gamma) ([#445](https://github.com/mandakan/splitsmith/issues/445)) ([2ea1a76](https://github.com/mandakan/splitsmith/commit/2ea1a76f0881685a9119c90e8ee7a2dfbd808168))
* **jobs:** worker runs detect_beep + shot_detect end-to-end (cross-process match resolution) ([#446](https://github.com/mandakan/splitsmith/issues/446)) ([1ac4d18](https://github.com/mandakan/splitsmith/commit/1ac4d1887691b3951dcbb55c7f88e81836633c88))
* presigned multipart upload for large raw videos ([#467](https://github.com/mandakan/splitsmith/issues/467)) ([#469](https://github.com/mandakan/splitsmith/issues/469)) ([64aa115](https://github.com/mandakan/splitsmith/commit/64aa115f8fef3faf4348296831b94753661bc17f))
* **saas:** audit-trim MP4 storage write-back (PR-epsilon part 1) ([#447](https://github.com/mandakan/splitsmith/issues/447)) ([f4be8ed](https://github.com/mandakan/splitsmith/commit/f4be8ede17a6a523bb21bbe32a3cf30f422cf489))
* **saas:** browser raw-video upload UX (hosted mode) ([#427](https://github.com/mandakan/splitsmith/issues/427)) ([a9e2056](https://github.com/mandakan/splitsmith/commit/a9e205632b00b03f63f2a8885e4a23cc9520bf6e))
* **saas:** database-enforced tenant isolation via Postgres RLS ([#450](https://github.com/mandakan/splitsmith/issues/450)) ([62833f7](https://github.com/mandakan/splitsmith/commit/62833f7fb5f33834dc2f6ee1439f574cf9cf4243))
* **saas:** docker-compose hosted-mode stack + splitsmith serve CLI ([#421](https://github.com/mandakan/splitsmith/issues/421)) ([a4d71b0](https://github.com/mandakan/splitsmith/commit/a4d71b067a8e9fa7ffd3bd5bdf5d80a2af33167e))
* **saas:** export media storage write-back (PR-epsilon part 2) ([#448](https://github.com/mandakan/splitsmith/issues/448)) ([47f3a95](https://github.com/mandakan/splitsmith/commit/47f3a95d62261183a74f3aa4b0d8fa2cf72e8ac9))
* **saas:** gate signups behind an allowlist toggle (anti-spam) ([#460](https://github.com/mandakan/splitsmith/issues/460)) ([3891aef](https://github.com/mandakan/splitsmith/commit/3891aefd9469ceca77931ca932f14d2deb9d50a4))
* **saas:** hosted-mode SPA cleanup ([#425](https://github.com/mandakan/splitsmith/issues/425)) ([#426](https://github.com/mandakan/splitsmith/issues/426)) ([33762a1](https://github.com/mandakan/splitsmith/commit/33762a16734c126ab04d6650bd583191b5dbbf2c))
* **saas:** in-house magic-link auth domain (auth-swap PR2a) ([#455](https://github.com/mandakan/splitsmith/issues/455)) ([005512a](https://github.com/mandakan/splitsmith/commit/005512a7ea66c3cb577092afc2d639c1c2310feb))
* **saas:** per-request/per-job tenant seam (auth-swap PR1) ([#451](https://github.com/mandakan/splitsmith/issues/451)) ([b1c425a](https://github.com/mandakan/splitsmith/commit/b1c425a5bf1831ceb4700aa089e135f208ca6a1d))
* **saas:** POST /api/shooters/{slug}/raw-videos/attach endpoint ([#433](https://github.com/mandakan/splitsmith/issues/433)) ([49514f1](https://github.com/mandakan/splitsmith/commit/49514f12c5c1810d2a64d2df33a40ac813f58b8f))
* **saas:** Procrastinate queue foundation (PR-alpha) ([#437](https://github.com/mandakan/splitsmith/issues/437)) ([ffda233](https://github.com/mandakan/splitsmith/commit/ffda233ed09b460b4ee5353d7d09c50d542fffdc))
* **saas:** raw_videos[] on MatchProject + v2-&gt;v3 migration (doc 05) ([#428](https://github.com/mandakan/splitsmith/issues/428)) ([9db77bc](https://github.com/mandakan/splitsmith/commit/9db77bcf21abfbe62c055a58067df48ba41ff08d))
* **saas:** Resend email sender for production magic-link delivery ([#456](https://github.com/mandakan/splitsmith/issues/456)) ([f3ea7b9](https://github.com/mandakan/splitsmith/commit/f3ea7b9e11818a897a8371ee0f7e82d63aff74fc))
* **saas:** SPA "attach to project" action in HostedUploadSurface ([#435](https://github.com/mandakan/splitsmith/issues/435)) ([150d5f7](https://github.com/mandakan/splitsmith/commit/150d5f78ddf2ed6e8b5df0b89888b1794d89756c))
* **saas:** SPA magic-link login surface (auth-swap PR2c) ([#454](https://github.com/mandakan/splitsmith/issues/454)) ([e2dfd02](https://github.com/mandakan/splitsmith/commit/e2dfd020d5c9eef7840cce2e468494d58e9168a8))
* **saas:** splitsmith worker CLI + compose worker service (PR-beta) ([#443](https://github.com/mandakan/splitsmith/issues/443)) ([ba67060](https://github.com/mandakan/splitsmith/commit/ba67060820be7c38797d410c0504e46985137436))
* **saas:** storage-aware resolve_video_path + worker download cache ([#434](https://github.com/mandakan/splitsmith/issues/434)) ([178a998](https://github.com/mandakan/splitsmith/commit/178a998aab9dcd27274373e6d5c045623ae95dd7))
* **saas:** swap magic-link email transport Resend -&gt; Lettermint ([#458](https://github.com/mandakan/splitsmith/issues/458)) ([64a9fc9](https://github.com/mandakan/splitsmith/commit/64a9fc9cbaaa17f206d68af715e7f1f6057595a5))
* **saas:** wire MagicLinkAuth + login routes; retire HostedLoopbackAuth (auth-swap PR2b) ([#453](https://github.com/mandakan/splitsmith/issues/453)) ([5c478e1](https://github.com/mandakan/splitsmith/commit/5c478e1be16e4476affef2e089e847551b6fd12c))
* **saas:** wire S3Storage in hosted mode + raw upload endpoint ([#424](https://github.com/mandakan/splitsmith/issues/424)) ([a68e00c](https://github.com/mandakan/splitsmith/commit/a68e00c6ef97664cd3f02ed614246226d55365e6))
* **saas:** worker pushes extracted audio to S3 (Phase 1) ([#436](https://github.com/mandakan/splitsmith/issues/436)) ([4dab5aa](https://github.com/mandakan/splitsmith/commit/4dab5aaf1b4a561f10efd8a3e331db72e7a3ee09))
* **storage:** introduce Storage abstraction with FilesystemStorage ([#407](https://github.com/mandakan/splitsmith/issues/407)) ([f16d672](https://github.com/mandakan/splitsmith/commit/f16d67272cb4bc386abf3a67e66846c7901f30b7))
* **storage:** open_stream for chunked reads on both backends ([#429](https://github.com/mandakan/splitsmith/issues/429)) ([e0d32bb](https://github.com/mandakan/splitsmith/commit/e0d32bb7919c9a79e5d4b8d9f236f06509a0c99e))
* **storage:** S3Storage backend wrapping boto3 (R2 / S3 / minio) ([#415](https://github.com/mandakan/splitsmith/issues/415)) ([f5931af](https://github.com/mandakan/splitsmith/commit/f5931af210e226c05731402d0f98d09e90d6f1fb))
* Tier 3 (user preferences) + Tier 4 (CLI URL emission) - singleton elimination complete ([#414](https://github.com/mandakan/splitsmith/issues/414)) ([4685a96](https://github.com/mandakan/splitsmith/commit/4685a96f91a92fdd05cbb6c96638a02abbfa07f2))
* **ui:** auto-prefetch slim models on UI launch ([#404](https://github.com/mandakan/splitsmith/issues/404)) ([8a27696](https://github.com/mandakan/splitsmith/commit/8a27696bed8a9ad0c79dd27fbbbafc213c99b42c))


### Bug Fixes

* **db:** apply procrastinate schema statement-by-statement (asyncpg) ([#440](https://github.com/mandakan/splitsmith/issues/440)) ([d153bd9](https://github.com/mandakan/splitsmith/commit/d153bd9798f5f83ea6c3ea25527ec22b6256ae17))
* **hosted:** NullPool for asyncpg loop-binding + HOSTED-LOCAL docs ([#423](https://github.com/mandakan/splitsmith/issues/423)) ([eaebdc9](https://github.com/mandakan/splitsmith/commit/eaebdc924b24154bdbc4d6700ea9d754222a4996))
* **hosted:** picker detail from store + default-select a shooter for per-shooter tabs ([#477](https://github.com/mandakan/splitsmith/issues/477)) ([f91c498](https://github.com/mandakan/splitsmith/commit/f91c498fb070911b8bcc7cd150f6afd1749f3f48))
* **hosted:** playback media-URL scoping + export overview/result write-back ([#472](https://github.com/mandakan/splitsmith/issues/472), [#8](https://github.com/mandakan/splitsmith/issues/8)) ([#473](https://github.com/mandakan/splitsmith/issues/473)) ([d75110e](https://github.com/mandakan/splitsmith/commit/d75110e4844fa3312694f1509544c66bc6e194ab))
* **queue:** pass conninfo directly to PsycopgConnector + worker round-trip smoke ([#444](https://github.com/mandakan/splitsmith/issues/444)) ([2a284cd](https://github.com/mandakan/splitsmith/commit/2a284cde6853cbb24bc7b16938b4d0a26f4fbc10))
* **saas:** hosted picker/bind resolves a match by match_id, not ephemeral path ([#475](https://github.com/mandakan/splitsmith/issues/475)) ([2ea9e9b](https://github.com/mandakan/splitsmith/commit/2ea9e9bc4631b06dea97ebdaa2e114d94b01f3ea))
* **serve:** feed engine StageData a sentinel scorecard time on export ([#471](https://github.com/mandakan/splitsmith/issues/471)) ([4a69614](https://github.com/mandakan/splitsmith/commit/4a6961401f9573862e9dcc6824046c47277bc249))
* **serve:** honor a "Mark reviewed" that lands mid-trim so shot-detect chains ([#478](https://github.com/mandakan/splitsmith/issues/478)) ([f713d82](https://github.com/mandakan/splitsmith/commit/f713d822571bd6229f792ae672bfa2bfda91d7d1))
* **serve:** hosted match state in Postgres (state refactor phases 1-2) ([#465](https://github.com/mandakan/splitsmith/issues/465)) ([a78ccbd](https://github.com/mandakan/splitsmith/commit/a78ccbdff217c98b2913d9b4ee3a66b72717155d))
* **serve:** let manually-timed stages export (manual matches were blocked) ([#470](https://github.com/mandakan/splitsmith/issues/470)) ([c0de9c4](https://github.com/mandakan/splitsmith/commit/c0de9c4b2769f1cffc41c3cf473394e420950d73))
* **serve:** surface splitsmith.* INFO logs (incl. console magic link) on stdout ([#466](https://github.com/mandakan/splitsmith/issues/466)) ([03fc6d6](https://github.com/mandakan/splitsmith/commit/03fc6d604971fa067335946b81f008c3209ebf01))
* **ui:** beep review plays the source video, not the cached trim ([#474](https://github.com/mandakan/splitsmith/issues/474)) ([df1c48e](https://github.com/mandakan/splitsmith/commit/df1c48e1d7012c8c6b6caac2068f77529689773b))
* **ui:** don't block graceful shutdown on the model prefetch ([#438](https://github.com/mandakan/splitsmith/issues/438)) ([be53a35](https://github.com/mandakan/splitsmith/commit/be53a35e76b1ab3cbfb65e7430e16a7aeedb2e37))
* **ui:** explain why per-shooter sections route to the shooter list ([#476](https://github.com/mandakan/splitsmith/issues/476)) ([a4cd589](https://github.com/mandakan/splitsmith/commit/a4cd5890b991500b06f557a6de57c94b0f084541))
* **upload:** drop blocking client-side hash; stream straight to upload ([#464](https://github.com/mandakan/splitsmith/issues/464)) ([317e469](https://github.com/mandakan/splitsmith/commit/317e46906afeec60bb2c855ad080ff39b621164e))


### Refactors

* **serve:** finish state refactor -- drop dead JSON-mirror code + worker re-merge retry (phases 3+4) ([#468](https://github.com/mandakan/splitsmith/issues/468)) ([1ea3342](https://github.com/mandakan/splitsmith/commit/1ea3342c014fad1d42b668497c8fbb1fedb50e40))
* **state:** match_root reads only the per-request ContextVar (Tier 1 step) ([#409](https://github.com/mandakan/splitsmith/issues/409)) ([cc135af](https://github.com/mandakan/splitsmith/commit/cc135af33e98d88e652dcadb52eccce7be58359f))
* **state:** retire legacy single-shooter projects (Tier 1 step 3) ([#411](https://github.com/mandakan/splitsmith/issues/411)) ([148e150](https://github.com/mandakan/splitsmith/commit/148e15083232a59d8d77cfea6b934edc82594d03))
* **state:** retire the bound singleton entirely (Tier 1 step 4) ([#412](https://github.com/mandakan/splitsmith/issues/412)) ([c0a07a4](https://github.com/mandakan/splitsmith/commit/c0a07a44f67001655228989e91674ece80f52bf8))
* **state:** shooter_root drops the Match-folder singleton fallback (Tier 1 step 2) ([#410](https://github.com/mandakan/splitsmith/issues/410)) ([090ffd3](https://github.com/mandakan/splitsmith/commit/090ffd30644219655588474bff34dd951b49f73f))


### Documentation

* **saas:** add singleton elimination map (doc 10) ([#408](https://github.com/mandakan/splitsmith/issues/408)) ([e2450ff](https://github.com/mandakan/splitsmith/commit/e2450ff080f77ee7dc3e15902a6d24a5ca1be490))
* **saas:** environment strategy (staging + prod) across providers ([#459](https://github.com/mandakan/splitsmith/issues/459)) ([e008722](https://github.com/mandakan/splitsmith/commit/e00872222513ade0780c765027f010b54665ff55))
* **site:** lead Quickstart with `splitsmith ui` from PyPI ([#402](https://github.com/mandakan/splitsmith/issues/402)) ([d5d48f9](https://github.com/mandakan/splitsmith/commit/d5d48f9519ce8d4205068415489c54780159741c))


### Build / CI

* bump actions/checkout v4 -&gt; v5 across workflows ([#463](https://github.com/mandakan/splitsmith/issues/463)) ([7603d2e](https://github.com/mandakan/splitsmith/commit/7603d2ef98dfd4ab54af914506f10d3324f8d8f8))
* **deploy:** Railway deploy workflow, .railwayignore, and Procrastinate DSN fix ([#461](https://github.com/mandakan/splitsmith/issues/461)) ([271d2ee](https://github.com/mandakan/splitsmith/commit/271d2ee70b7c0ff1a40ce5e66f92f4e3f77193e3))
* **docker:** build the SPA inside the image (Node stage) ([#457](https://github.com/mandakan/splitsmith/issues/457)) ([68dc46a](https://github.com/mandakan/splitsmith/commit/68dc46accc74ddda8acd8fbefed6609170a199ce))

## [0.3.0](https://github.com/mandakan/splitsmith/compare/v0.2.1...v0.3.0) (2026-05-25)


### Features

* **beep-review:** single home for beep work; trim audit page ([#399](https://github.com/mandakan/splitsmith/issues/399)) ([9ecf999](https://github.com/mandakan/splitsmith/commit/9ecf9998f94edeb5420e3a982f97ae4edb2114f0))
* **brand:** hero + og:image, new tagline, audit shortcut hints ([#401](https://github.com/mandakan/splitsmith/issues/401)) ([40aa55a](https://github.com/mandakan/splitsmith/commit/40aa55ac56da0e9c81ae373554b9dc8816f4b2e0))

## [0.2.1](https://github.com/mandakan/splitsmith/compare/v0.2.0...v0.2.1) (2026-05-24)


### Bug Fixes

* **docs:** use absolute GitHub URLs for README images on PyPI ([#398](https://github.com/mandakan/splitsmith/issues/398)) ([de435a6](https://github.com/mandakan/splitsmith/commit/de435a6981b0532f05c159a73da86a9d107bf6af))

## 0.2.0 (2026-05-24)

First public release.

Extract IPSC shot splits from head-mounted camera footage. Detect shots
via a 3-voter ensemble (envelope onset / CLAP / GBDT-with-PANN), produce
a CSV of splits, and emit an FCPXML timeline with per-shot markers and
optional overlay clips for Final Cut Pro.

Install:

```
uv tool install splitsmith
```

After install, run `splitsmith fetch-models` to pre-download the ~440 MB
of ONNX detection artifacts (otherwise they download on first detection).
