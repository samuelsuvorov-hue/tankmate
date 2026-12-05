# Tankmate

3D chess where every piece is a WWII tank. Play the computer (Elo 100–2400), the Stalin bot, a friend on the same screen, or people online (online play works on the claude.ai version of the page).

**Play it:** https://samuelsuvorov-hue.github.io/tankmate/

- German set (Panzer II, Sturmtiger, Panther A, Maus, Tiger E, King Tiger) and Soviet set (T-26, T-34, IS-2, KV-1, KV-2, IS-3), picked in *Tank skins*
- Finishers on checkmate: a white flag from the King Tiger, or a Katyusha strike on the IS-3
- Lessons, quizzes, puzzles, an AI coach, and a situation creator

## Files

- `index.html` – the whole game (three.js r128)
- `openings.js`, `puzzles.js`, `quiz.js` – lesson data
- `models/*.glb` – the tanks, shrunk with `tools/piecepack.py`
- `python3 build.py` – writes `docs/` (this site), `dist/` (the claude.ai artifact) and a self-contained desktop copy

## Model credits

All models are from Sketchfab, used under their Creative Commons licences:

| Piece | Model | Author | Licence |
|---|---|---|---|
| Pawn (German) | [German Panzer 2 low-poly](https://sketchfab.com/3d-models/german-panzer-2-low-poly-5641cc87968c40c483b634927f062a54) | jimhatama | CC BY 4.0 |
| Knight (German) | [G62 Roket Sturmtiger](https://sketchfab.com/3d-models/g62-roket-sturmtiger-wot-fcfaf26d366140a68f146f1e6e0da544) | kubasovmaks999 | CC BY 4.0 |
| Bishop (German) | [Panther-A (Mid prod.)](https://sketchfab.com/3d-models/panther-a-mid-prod-e2c1ac6e9cd64db3a26bf47131b6d642) | 42manako | CC BY-NC 4.0 |
| Rook (German) | [Maus German Tank](https://sketchfab.com/3d-models/maus-german-tank-2aa608b691c54b5cb3e845c2122ba2b9) | Gerhald | CC BY 4.0 |
| Queen (German) | [Tank Tiger Ausf. E 1:16](https://sketchfab.com/3d-models/tank-tiger-ausf-e-116-9bb284efd5d24717bcd5e9a505d9cec9) | T-FLEX CAD ST | CC BY-NC 4.0 |
| King (German) | [Tank Tiger 2](https://sketchfab.com/3d-models/tank-tiger-2-f23650309a294143a7811737ca314219) | maximus0075550 | CC BY 4.0 |
| Pawn (Soviet) | [T-26 UE](https://sketchfab.com/3d-models/t-26-ue-23409ef7654c41b3a8db0705687be79a) | vlassoffee | CC BY 4.0 |
| Knight (Soviet) | [Tank T34](https://sketchfab.com/3d-models/tank-t34-c49c38d0165b4afcb074e0df1498b7be) | Long Nguyễn | CC BY 4.0 |
| Bishop (Soviet) | [IS-2 (1945)](https://sketchfab.com/3d-models/is-2-1945-3d5606eb80e14e5ea045db53d475d3c9) | Dmitry Hlebov | CC BY 4.0 |
| Rook (Soviet) | [KV-1](https://sketchfab.com/3d-models/kv-1-1-f23cf9b8822a4ad48f068a2c51c44848) | Artem Goyko | CC BY 4.0 |
| Queen (Soviet) | [KV-2 heavy tank 1940](https://sketchfab.com/3d-models/kv-2-heavy-tank-1940-ba8b84d78c0a42038cf2eaa4210ef296) | Comrade1280 | CC BY 4.0 |
| King (Soviet) | [IS-3 Heavy Tank](https://sketchfab.com/3d-models/is-3-heavy-tank-toshueyi-4a885f0c252d4d5fadf1df6fb77aa92b) | Joanthan To | CC BY 4.0 |
| Finisher | [BM-13 Katyusha HD](https://sketchfab.com/3d-models/bm-13-katyusha-hd-30b1f187b63142bdb3b40a686fe4101b) | MMD_SonicNewYear | CC BY 4.0 |
| Trees | [Pine tree](https://sketchfab.com/3d-models/pine-tree-e52769d653cd4e52a4acff3041961e65) | Andriy Shekh | CC BY 4.0 |
| Craters | [S4_crater](https://sketchfab.com/3d-models/s4-crater-85075aac30ce45b8ba4bb4037342743a) | Cradle of the Cube | CC BY 4.0 |

The models were simplified and recoloured for the game. Licences: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) (no commercial use).
