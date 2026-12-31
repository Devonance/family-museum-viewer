# Lyria 4 prompts for the museum

One tune runs through the whole building, four notes: **D, F, E, A**. Every room plays it on the instruments of its own time, so walking through a door sounds like the same song remembered by somebody older.

**How to make a piece.** Paste a prompt into Lyria 4, set the length to 2:40, and download the MP3. Rename it to the file name shown, put it in `assets/music/`, and run `python tools/music.py`. The room plays it from then on. Rooms without a file of their own play their floor's music, and floors without one play the theme.

**Start with these eight:** `level0` to `level6`, and `mark0`. They cover the whole building.

## How the music changes as you walk

- Every piece is **72 BPM, in 4/4, in D minor or F major, and 2:40 long**, which is 48 whole bars. That is what lets any two of them overlap without a clash. If a take drifts from this, make another.
- **Same floor, next room:** a 4 second crossfade. The new piece starts at the same place in the bar as the old one.
- **Up or down one floor:** the same crossfade, while a filter narrows or widens the sound. Older floors sound smaller and closer, like the rooms.
- **A jump of a century or more through the portal:** the music drops to the portal's own sound for a second, then the new room fades in.
- **While a story is being told** the music sinks to a quarter of its level and comes back afterwards.

## The floors

### Today
File: `level0.mp3`. Heard in: every room of that floor without its own piece, and its stairs. Length: 2:40.

```text
Modern museum ambience, warm and close. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: felt upright piano, soft cello, a breath of analogue synth pad. Recorded close, in a real room with natural wooden resonance.
[00:00] Single piano notes with long gaps, the tune heard once.
[00:53] Cello takes the tune over a held chord.
[01:47] Piano and cello together, then thinning to single notes.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### The 1900s
File: `level1.mp3`. Heard in: every room of that floor without its own piece, and its stairs. Length: 2:40.

```text
American small-town music of the 1920s to 1940s, played gently. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: muted cornet, clarinet, upright piano, brushed snare, double bass. Recorded close, in a real room with natural wooden resonance.
[00:00] Stride piano slowed to a walk, brushes barely there.
[00:53] Muted cornet plays the tune, clarinet answers.
[01:47] Piano alone with bass, like a dance hall after closing.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### The 1800s
File: `level2.mp3`. Heard in: every room of that floor without its own piece, and its stairs. Length: 2:40.

```text
Parlour music of the American 1800s. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: square piano, violin, cello, small reed organ. Recorded close, in a real room with natural wooden resonance.
[00:00] Square piano plays the tune plainly, as if for the family.
[00:53] Violin joins and the harmony opens to F major.
[01:47] Reed organ holds long chords while the piano slows.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### The 1700s
File: `level3.mp3`. Heard in: every room of that floor without its own piece, and its stairs. Length: 2:40.

```text
Colonial chamber music of the 1700s. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: harpsichord, wooden flute, baroque violin, viola da gamba. Recorded close, in a real room with natural wooden resonance.
[00:00] Harpsichord spells the tune in broken chords.
[00:53] Wooden flute carries it, gamba walking underneath.
[01:47] Violin and flute in simple counterpoint, then harpsichord alone.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### The 1600s
File: `level4.mp3`. Heard in: every room of that floor without its own piece, and its stairs. Length: 2:40.

```text
Plain music of the 1600s, early New England and northern Europe. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: bass viol, treble viol, lute, small wooden recorder. Recorded close, in a real room with natural wooden resonance.
[00:00] Bass viol alone, open strings, the tune like a psalm.
[00:53] Lute and treble viol join in two parts.
[01:47] Recorder above a held low note, then the viol alone.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### The 1500s
File: `level5.mp3`. Heard in: every room of that floor without its own piece, and its stairs. Length: 2:40.

```text
Tudor household music. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: viol consort, lute, virginals, soft tabor. Recorded close, in a real room with natural wooden resonance.
[00:00] Lute plays the tune over a drone.
[00:53] Viol consort answers in four parts.
[01:47] Virginals ornament the tune, the tabor fades.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Under construction
File: `level6.mp3`. Heard in: every room of that floor without its own piece, and its stairs. Length: 2:40.

```text
Medieval fragments, open air and wind. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: hurdy-gurdy drone, wooden flute, psaltery, distant hand bell. Recorded close, in a real room with natural wooden resonance.
[00:00] Wind and a low drone, two notes of the tune only.
[00:53] Psaltery finds the third note.
[01:47] The flute plays all four notes once, and the drone goes on.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```


## The rooms

### The Family Museum
File: `entrance.mp3`. Heard in: this room. Length: 2:40.

```text
Civic and welcoming, a great stone hall in the morning. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: string quartet, French horn, harp. Recorded close, in a real room with natural wooden resonance.
[00:00] Horn plays the tune softly from far away.
[00:53] Strings gather under it.
[01:47] Harp and quartet, bright and calm.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### The Street
File: `street.mp3`. Heard in: this room. Length: 2:40.

```text
Quiet city street outside two great museums, early evening. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: solo clarinet, vibraphone, double bass, brushed cymbal. Recorded close, in a real room with natural wooden resonance.
[00:00] Vibraphone chords like street lamps coming on.
[00:53] Clarinet strolls through the tune.
[01:47] Bass and vibraphone alone.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### The Garden
File: `garden.mp3`. Heard in: this room. Length: 2:40.

```text
A walled garden in summer. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: nylon guitar, flute, celesta. Recorded close, in a real room with natural wooden resonance.
[00:00] Guitar picks the tune slowly.
[00:53] Flute answers like a bird.
[01:47] Celesta and guitar, very light.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Your Father's People
File: `father0.mp3`. Heard in: this room. Length: 2:40.

```text
Warm American folk of living memory. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: steel-string guitar, upright piano, pedal steel, soft bass. Recorded close, in a real room with natural wooden resonance.
[00:00] Fingerpicked guitar alone.
[00:53] Pedal steel sighs the tune.
[01:47] Piano and guitar, like a kitchen at night.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Your Mother's People
File: `mother0.mp3`. Heard in: this room. Length: 2:40.

```text
Gentle 1960s and 1970s home warmth. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: felt piano, acoustic guitar, warm electric piano, cello. Recorded close, in a real room with natural wooden resonance.
[00:00] Electric piano chords, hushed.
[00:53] Cello takes the tune.
[01:47] Felt piano alone, tender.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Billie Bee Museum
File: `mark0.mp3`. Heard in: this room. Length: 2:40.

```text
Bright, generous and a little playful, made for a woman who loved the color red. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: pizzicato strings, clarinet, celesta, small accordion. Recorded close, in a real room with natural wooden resonance.
[00:00] Pizzicato strings hum along lightly, a clarinet trill like a bumblebee.
[00:53] Accordion plays the tune with a smile, F major.
[01:47] Clarinet and celesta together, warm and affectionate.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### The Moores
File: `moore0.mp3`. Heard in: this room. Length: 2:40.

```text
A railroad family on the Missouri River. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: harmonica, dobro, upright piano, brushed snare in a slow train rhythm. Recorded close, in a real room with natural wooden resonance.
[00:00] Brushes like wheels on rails, far away.
[00:53] Harmonica plays the tune.
[01:47] Dobro and piano, the train passing out of hearing.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### The Denhams and Brittains
File: `denham0.mp3`. Heard in: this room. Length: 2:40.

```text
Country life in Iowa, Idaho and Oregon. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: fiddle, mandolin, parlour guitar, pump organ. Recorded close, in a real room with natural wooden resonance.
[00:00] Guitar and mandolin, unhurried.
[00:53] Fiddle sings the tune low.
[01:47] Pump organ holds, fiddle ends alone.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Horton (1900 to 2000)
File: `horton1.mp3`. Heard in: this room. Length: 2:40.

```text
Omaha and the plains, 1920s. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: tenor banjo very soft, clarinet, upright piano, brushes. Recorded close, in a real room with natural wooden resonance.
[00:00] Banjo and piano at walking pace.
[00:53] Clarinet takes the tune.
[01:47] Piano alone.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Sutton (1900 to 2000)
File: `sutton1.mp3`. Heard in: this room. Length: 2:40.

```text
A photographer's studio in Nebraska, 1910s. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: salon piano, violin, cello. Recorded close, in a real room with natural wooden resonance.
[00:00] Slow salon waltz feeling inside 4/4.
[00:53] Violin plays the tune sweetly.
[01:47] Piano and cello.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Hett (1900 to 2000)
File: `hett1.mp3`. Heard in: this room. Length: 2:40.

```text
A Kansas farm before dawn. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: pump organ, fiddle, acoustic guitar. Recorded close, in a real room with natural wooden resonance.
[00:00] Pump organ breathes one chord.
[00:53] Fiddle plays the tune plainly.
[01:47] Guitar and fiddle.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Suffield (1900 to 2000)
File: `suffield1.mp3`. Heard in: this room. Length: 2:40.

```text
A full family album in Kansas. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: parlour guitar, accordion, clarinet. Recorded close, in a real room with natural wooden resonance.
[00:00] Guitar picks the tune.
[00:53] Accordion hums beneath.
[01:47] Clarinet and guitar.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Horton (1800 to 1900)
File: `horton2.mp3`. Heard in: this room. Length: 2:40.

```text
Victorian parlour with a dark corner. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: square piano, viola, cello, glass harmonica. Recorded close, in a real room with natural wooden resonance.
[00:00] Low piano octaves.
[00:53] Viola carries the tune, uneasy.
[01:47] Glass harmonica above a cello note.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Sutton (1800 to 1900)
File: `sutton2.mp3`. Heard in: this room. Length: 2:40.

```text
Wagons moving one county west. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: fiddle, hammered dulcimer, bowed bass. Recorded close, in a real room with natural wooden resonance.
[00:00] Dulcimer like wheels.
[00:53] Fiddle plays the tune, wide open.
[01:47] Bass and fiddle.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Hett (1800 to 1900)
File: `hett2.mp3`. Heard in: this room. Length: 2:40.

```text
From a Hessian village to Kansas. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: zither, violin, cello, small reed organ. Recorded close, in a real room with natural wooden resonance.
[00:00] Zither spells the tune like a village song.
[00:53] Violin answers, sea-like cello under it.
[01:47] Reed organ, wide and calm.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Suffield (1800 to 1900)
File: `suffield2.mp3`. Heard in: this room. Length: 2:40.

```text
A farm on the moor and a German colony in Russia. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: reed organ, viola with drone strings, clarinet. Recorded close, in a real room with natural wooden resonance.
[00:00] One long organ note, wind in it.
[00:53] Viola plays the tune over a drone.
[01:47] Clarinet, far away.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Horton (1700 to 1800)
File: `horton3.mp3`. Heard in: this room. Length: 2:40.

```text
Massachusetts before and after the Revolution. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: wooden fife played softly, baroque violin, field drum very distant, cello. Recorded close, in a real room with natural wooden resonance.
[00:00] Fife alone across a valley.
[00:53] Violin takes the tune.
[01:47] Distant drum and cello.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Sutton (1700 to 1800)
File: `sutton3.mp3`. Heard in: this room. Length: 2:40.

```text
A tavern on the Tennessee frontier. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: fiddle, English guitar, jaw harp, bass viol. Recorded close, in a real room with natural wooden resonance.
[00:00] English guitar picks the tune.
[00:53] Fiddle joins, slow and swinging.
[01:47] Bass viol and guitar.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Hett (1700 to 1800)
File: `hett3.mp3`. Heard in: this room. Length: 2:40.

```text
Village church in Hesse, 1700s. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: small positive organ, two recorders, viola da gamba. Recorded close, in a real room with natural wooden resonance.
[00:00] Organ flute stop plays the tune like a chorale.
[00:53] Recorders in thirds.
[01:47] Organ alone.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Suffield (1700 to 1800)
File: `suffield3.mp3`. Heard in: this room. Length: 2:40.

```text
Tidewater Virginia, candles and tobacco land. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: harpsichord, transverse flute, cello. Recorded close, in a real room with natural wooden resonance.
[00:00] Harpsichord, stately.
[00:53] Flute carries the tune.
[01:47] Cello with sparse harpsichord.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Horton (1600 to 1700)
File: `horton4.mp3`. Heard in: this room. Length: 2:40.

```text
First houses of New England, 1640. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: bass viol, cittern, wooden recorder. Recorded close, in a real room with natural wooden resonance.
[00:00] Cittern plucks the tune by the fire.
[00:53] Bass viol answers.
[01:47] Recorder and cittern.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Sutton (1600 to 1700)
File: `sutton4.mp3`. Heard in: this room. Length: 2:40.

```text
A river town in Connecticut, 1650. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: treble viol, lute, frame drum very soft. Recorded close, in a real room with natural wooden resonance.
[00:00] Lute alone.
[00:53] Viol sings the tune.
[01:47] Both, then only the drum's pulse.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Hett (1600 to 1700)
File: `hett4.mp3`. Heard in: this room. Length: 2:40.

```text
A German village after the Thirty Years War. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: bass viol, hurdy-gurdy, wooden flute. Recorded close, in a real room with natural wooden resonance.
[00:00] Hurdy-gurdy drone, bare.
[00:53] Flute gives fragments of the tune.
[01:47] Viol completes it.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Suffield (1600 to 1700)
File: `suffield4.mp3`. Heard in: this room. Length: 2:40.

```text
East Frisia, dykes and flat water. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: small organ, nyckelharpa, low drum like a wave. Recorded close, in a real room with natural wooden resonance.
[00:00] Organ note and slow wave.
[00:53] Nyckelharpa plays the tune.
[01:47] Organ and nyckelharpa.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Horton (before 1600)
File: `horton5.mp3`. Heard in: this room. Length: 2:40.

```text
A Norfolk parish, 1560. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: viol consort, lute. Recorded close, in a real room with natural wooden resonance.
[00:00] One viol alone.
[00:53] Consort in plain chords.
[01:47] Lute takes the tune.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Sutton (before 1600)
File: `sutton5.mp3`. Heard in: this room. Length: 2:40.

```text
A clothier's house in Essex, 1550. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: virginals, lute, treble recorder. Recorded close, in a real room with natural wooden resonance.
[00:00] Virginals tick like a loom.
[00:53] Recorder plays the tune.
[01:47] Lute and virginals.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### The Reading Room
File: `reading1.mp3`. Heard in: this room. Length: 2:40.

```text
A library at night. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: felt piano, bass clarinet, soft vibraphone. Recorded close, in a real room with natural wooden resonance.
[00:00] Piano, page by page.
[00:53] Bass clarinet thinks its way through the tune.
[01:47] Vibraphone and piano.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### The Hall of Cousins
File: `cousins2.mp3`. Heard in: this room. Length: 2:40.

```text
Grand but amused, a hall of famous distant cousins. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: small salon orchestra, harp, bassoon. Recorded close, in a real room with natural wooden resonance.
[00:00] Harp and pizzicato.
[00:53] Bassoon plays the tune with dry humor.
[01:47] Strings bow politely.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### The Courtroom
File: `court2.mp3`. Heard in: this room. Length: 2:40.

```text
A courtroom waiting for the jury. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: solo cello, low piano, ticking wooden block. Recorded close, in a real room with natural wooden resonance.
[00:00] Clock-like wood and low piano.
[00:53] Cello argues with the tune.
[01:47] Silence between single notes.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### The Armoury
File: `arms2.mp3`. Heard in: this room. Length: 2:40.

```text
Soldiers remembered by those at home. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: muted trumpet, harmonium, cello, very distant field drum. Recorded close, in a real room with natural wooden resonance.
[00:00] Harmonium holds one chord.
[00:53] Muted trumpet plays the tune once.
[01:47] Cello and faraway drum, tired, never triumphant.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### The Kitchen
File: `kitchen3.mp3`. Heard in: this room. Length: 2:40.

```text
Work by the hearth. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: fiddle, wooden spoons very soft, mountain dulcimer. Recorded close, in a real room with natural wooden resonance.
[00:00] Dulcimer in a spinning rhythm.
[00:53] Fiddle hums the tune.
[01:47] Spoons and dulcimer slow down.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### The Counting House
File: `count3.mp3`. Heard in: this room. Length: 2:40.

```text
Wills, coins and quills. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: harpsichord, plucked bass viol, bassoon. Recorded close, in a real room with natural wooden resonance.
[00:00] Harpsichord counts.
[00:53] Bassoon plays the tune, dry and exact.
[01:47] One last harpsichord line, like a total.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### The Quiet Room
File: `quiet3.mp3`. Heard in: this room. Length: 2:40.

```text
Grave and respectful. Memory of enslaved people. Almost nothing happens. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: one low cello, one deep piano note at a time. Recorded close, in a real room with natural wooden resonance.
[00:00] A single held cello note.
[00:53] The cello plays the first two notes of the tune and stops.
[01:47] Long silence with a last piano note.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### Between Decks
File: `ship4.mp3`. Heard in: this room. Length: 2:40.

```text
Below deck in the Atlantic, 1630s. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: bass viol, creaking wood, concertina, low drum like a swell. Recorded close, in a real room with natural wooden resonance.
[00:00] Slow swell and creaking wood.
[00:53] Concertina breathes the tune.
[01:47] Viol alone, land still far off.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### The Meeting House
File: `meeting4.mp3`. Heard in: this room. Length: 2:40.

```text
A meeting house without an organ. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: four viols like a congregation, no ornament. Recorded close, in a real room with natural wooden resonance.
[00:00] One viol lines out the psalm-like tune.
[00:53] The others follow, slightly behind.
[01:47] All in unison.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### The Great Hall
File: `hall5.mp3`. Heard in: this room. Length: 2:40.

```text
Great hall of kings that turned out not to be ours. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: sackbuts, cornett, viols, regal organ. Recorded close, in a real room with natural wooden resonance.
[00:00] Sackbuts begin a royal entrance.
[00:53] It slips politely into the modest family tune.
[01:47] A single lute, smiling.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```

### The Unwritten Room
File: `unwritten5.mp3`. Heard in: this room. Length: 2:40.

```text
A room for names nobody wrote down. 72 BPM, 4/4, D minor leaning to F major. Built around one slow four-note tune: D, F, E, A.
Players: glass harmonica, solo viol harmonics. Recorded close, in a real room with natural wooden resonance.
[00:00] Almost silent harmonics.
[00:53] Two notes of the tune.
[01:47] The air after them.
Quiet and unhurried, with room for a speaking voice. Instrumental, no vocals. The last bar leads back into the first, so it can repeat.
```


## Where the prompt style comes from
Lyria 4 follows genre, tempo, key, named instruments, playing style, the word "instrumental" and `[mm:ss]` section marks: [Gemini API prompt guide](https://ai.google.dev/gemini-api/docs/lyria-prompt-guide), [DeepMind prompt guide](https://deepmind.google/models/lyria/prompt-guide/), [Google Cloud prompt guide](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/music/music-gen-prompt-guide).
