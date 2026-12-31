# Rent 2027 reel: photo credits

All photos are from Wikimedia Commons, cropped and tinted. Each is credited on screen while it shows.

| Photo | Author | License | Source |
|---|---|---|---|
| `ph/1.jpg` The Big Six in Abu Dhabi | Tms2007 | CC BY-SA 4.0 | https://commons.wikimedia.org/?curid=148262999 |
| `ph/2.jpg` Abu Dhabi, Corniche 3 | giggel | CC BY 3.0 | https://commons.wikimedia.org/?curid=53367270 |
| `ph/3.jpg` Abu Dhabi skylines 2014 | Wadiia | CC BY-SA 4.0 | https://commons.wikimedia.org/?curid=37137962 |

Clip order: IMG_5376, 5377, 5379, 5381, 5383. `index.html` holds the graphics and their timings; `render.js` renders them, `base.sh` joins the trimmed clips and `comp.sh` makes the picture. Its sound had gaps, so `audio.py` builds the voice track and that is muxed over the picture (`-c:v copy`); `ver.py` checks the result against the original clips. The raw clips are not stored here.
