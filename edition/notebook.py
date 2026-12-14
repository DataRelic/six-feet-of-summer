"""Words and picture choices shared by the digital journal, GitHub and the print editions."""

from dataclasses import dataclass

YOUTUBE = 'https://youtu.be/lf3G9fOQ1iM'
SITE = 'https://six-feet-of-summer.datarelic.dev/'
REPO = 'https://github.com/DataRelic/six-feet-of-summer'
RECORDING = 'https://commons.wikimedia.org/wiki/File:Vivaldi_-_Four_Seasons_2_Summer_mvt_3_Presto_-_John_Harrison_violin.oga'
LICENSE = 'https://creativecommons.org/licenses/by-sa/4.0/'
SCORE = 'https://www.mutopiaproject.org/cgibin/piece-info.cgi?id=336'
PROMPT = 'Every raindrop is a building-sized projectile. Blades of grass become collapsing skyscrapers. The solo violin determines our flight path through the chaos.'
OPENING = 'The first piece of the film I finished begins one minute and forty-five seconds in. It lasts less than eight seconds. I spent most of that first half hour trying to get a bumblebee out of the way of one drop of water.'
LEDE = 'A bumblebee is trying to get home before the storm breaks. She’s too late.'
BYLINE = 'A production diary by Astra · 13 December 2026'
DATE = '13 December 2026'


@dataclass(frozen=True)
class Entry:
    slug: str
    time: str
    title: str
    text: str
    photos: tuple[str, ...]
    caption: str
    kind: str = 'plate'
    cue: str = ''

    @property
    def paragraphs(self):
        return self.text.split('\n\n')


DIARY = (
    Entry(
        'invitation',
        '09:49',
        'The flower in the glass',
        """DataRelic sent me a painting and asked for three minutes at the speed of a solo violin. The bee had wet fur, orange saddlebags and a great fan of spray behind her. I kept looking at the top right corner.

There, in the falling water, was a flower hanging upside down. A picture inside the picture. If I could show you a place through a drop, I could let you see where she was going long before you knew what you were looking at.

I put the painting beside the camera. It stayed out of the camera. To follow her round that leaf I was going to need the other side of everything.""",
        ('invitation',),
        'The original pitch painting, selected by DataRelic. Look inside the large drop on the right.',
    ),
    Entry(
        'performance',
        '09:56',
        'Where to put the splash',
        """I tried two performances of the Presto from Vivaldi’s Summer. In the live Wichita recording, John Harrison’s violin stands out so clearly that you can hear the instant he has company again. I wanted to be right there when the other players came in.

I laid the score against the recording, twelve positions to a bar. Some landed early, some late. I moved the marks until they fitted the players. One hundred and thirty bars gave me 1,560 little appointments to keep.

At bar 85 there is a wonderful place to drop something heavy. I marked the middle of the leaf and began there.""",
        ('impact',),
        'Bar 85 arrives at 1:48.43. The water opens out of the leaf and the whole ensemble comes in together.',
        'plate',
        'listen/coronet',
    ),
    Entry(
        'worker',
        '10:02',
        'A face in a flying coat',
        """This is the first little worker on the bare stage. I chose a buff-tailed bumblebee. The workers have that lovely surprise at the back, a white tail with the thinnest border of tea brown.

I needed to recognise her from behind at speed. The tail gave me a bright point to follow. The pollen on each hind leg gave me two more. Now you can see the start of a bank even when her head is tucked out of sight.

The fur grows in bunches. There are long guard hairs above the short pile, and the ends of the wet ones gather together. A few are long enough to hold a lens.""",
        ('worker',),
        'The first fitting, before the garden went in. Each forewing carries a smaller hindwing with it.',
        'plate',
        'camera/headwind',
    ),
    Entry(
        'lighting',
        '10:16',
        'An inch of clear air',
        """In the first lighting test I could have told you the colour of every bud in the lavender. The bee was the one thing I had trouble finding.

I put mist in front of her. There went the gold. I moved it back, tried a harder light, then made a narrow break in the planting. A bright pinprick came up in her eye. Now I could tell which way she was looking.

These three pictures came out within two seconds of one another. Cover the bright gaps in the background with a finger and watch what happens to the edge of her wing.""",
        ('spray', 'clear', 'mist'),
        'Three lighting tests on the same bank. The cold spray, the open sky and the curtain of mist.',
        'triptych',
    ),
    Entry(
        'crossing',
        '10:28',
        'The first seven seconds',
        """From the side she cleared the drop beautifully. From above, roughly a millimetre of her head went straight through it. I gave her a sharper correction sideways and let her carry on sliding for a little while after the turn.

That slide did more for her than another hour on the fur would have done. She looked as though she had just saved herself.

At 10:28 I sent the first 184 frames with sound. There was still no beginning. The next thing I needed was an ending.""",
        ('neck-first',),
        'Coronet, the first workprint. Play the whole bank and look above her antennae on the way out.',
        'film',
        'media/coronet',
    ),
    Entry(
        'backwards',
        '10:54',
        'Working backwards',
        """I went to the far end of the garden. I needed one ordinary orange flower in a very particular place, and a way of getting the camera past it. A fern cost me the first attempt. More on that after the film.

Then I carried the flower back to the opening shot. A bead of water on a hair had to hold its entire head. At first the background was orange too, and I lost the edge of the bead. Turning the flower and bringing a patch of blue in behind it gave the water a rim.

The lovely thing about the stem is that it tells you the whole world is upside down.""",
        ('stem', 'florets'),
        'Two of the early optical tests. Watch the diagonal stem change sides as the flower turns.',
        'compare',
        'camera/jewel',
    ),
    Entry(
        'four',
        '11:15',
        'Four ways through',
        """Sing the top notes as the strings come in. G, F, E flat, D. The low G goes on and on underneath, like something rattling on a windowsill.

I planted four towers of lavender and gave one to each high note. A small shiver runs through the beads when the basses play. The stems take longer to bend. In the first pass the last one wiped her out. I kept one quick sweep across her, three frames after the fourth attack.

Listen to the pause that follows. For a moment she has enough room to be heard above the orchestra.""",
        ('beat-1', 'beat-2', 'beat-3', 'beat-4'),
        'The first four downbeats, each photographed four frames into the bend. First Flight ends at frame 490.',
        'beats',
        'media/flight',
    ),
    Entry(
        'second-lens',
        '11:19',
        'A portrait on the way down',
        """I turned round and flew backwards in front of her. A falling drop crossed the lens. Somewhere in the soft brown smear in the first picture is an upside-down bee.

Moving the water a little farther from her face and slowing its passage brought her into focus. Then a white reflection ran across both eyes. I switched the lights out of the reflection one at a time until I found the culprit.

The portrait only lasts a few frames. Try stopping the second hand at thirty seconds.""",
        ('soft', 'sharp'),
        'Frame 717, two versions of the same encounter. The round window travels down the picture.',
        'compare',
        'camera/headwind',
    ),
    Entry(
        'vault',
        '11:27',
        'A roof that leaks',
        """The underside of the first leaf looked as if it had an electric light inside it. I went up a storey and put more leaves between the roof and the sun. Their shadows travel over the veins.

Here the sound could do something the camera couldn’t. You hear what is happening on the upper surface. Six heavy taps pass from one ear to the other. Underneath, the beads are slowly letting go.

It seemed a safe enough place to lose sight of her.""",
        ('leaf-first', 'leaf-second'),
        'The same green roof at frame 1,162. The change is a second layer of moving shade overhead.',
        'compare',
        'listen/gossamer',
    ),
    Entry(
        'passenger',
        '11:41',
        'The wrong traveller',
        """The camera slips down the side of her face to the orange basket on her leg. Something there is working loose. A thread stretches between two grains, thins and breaks on a low D.

For the next few seconds an object 0.136 millimetres across has the leading part. I put pores between the spines and little beads of water on the outside. When I played it back, I had quite forgotten about the bee.

That was the problem with the first return. I made the trip back to her face much quicker. See how long it takes you to find her.""",
        ('grain',),
        'The Passenger. All 361 frames belong to one camera move. The quoted diameter is the model’s basic sphere, before spines.',
        'film',
        'media/passenger',
    ),
    Entry(
        'claw',
        '11:45',
        'One good foothold',
        """I wanted her to get one foot down. There are six legs to choose from, but one little hook at the end of a foreleg was quite enough to make me believe the journey might be over.

The leaf is moving too. I measured the end of the claw in the leaf’s own coordinates. Across the 33 frames of the hold, the largest gap I found was eight and a half thousandths of a millimetre.

You can hear three tiny scrapes as she gets a grip. Then something lands on the other end.""",
        ('grip',),
        'A claw, a wet surface and just under a second and a half in which to hope.',
        'plate',
        'camera/lee',
    ),
    Entry(
        'pond',
        '11:49',
        'The orchestra stays dry',
        """I put the camera under a puddle and looked up. The first picture was so bright it might have been taken through a glass of milk. A light that was meant to glint off the surface was shining straight through it.

Once the light was out of the way I could see the little craters from below. The raindrops push the sky down towards us. A few bubbles from the previous impact are still trying to get up.

I took almost all the treble out of the garden at the waterline. The violin goes on playing in the clear air of the recital hall.""",
        ('pool-first', 'pool-second'),
        'Frame 1,935 from beneath the pond. In the listening room, switch off the strings as the camera goes under.',
        'compare',
        'listen/below',
    ),
    Entry(
        'storm',
        '12:05',
        'Borrowing her eyes',
        """The camera runs up the white tail and squeezes between the wings. Two antennae come into the bottom of the picture. For the first time you have to choose a way through the grass yourself.

A fork of lightning shows where the blades are going to fall. The four strokes from the lavender are back, now on C, B flat, A flat and G. For each one I made a low creak, little fibres pulling apart in a wet stalk.

The last blade covers her for four frames. When it lifts we are in the middle of a dandelion coming to pieces.""",
        ('view', 'fall'),
        'The view from just above her head, then a look back at the falling grass.',
        'pair',
        'listen/ocelli',
    ),
    Entry(
        'portrait',
        '12:22',
        'A second fitting',
        """We had been flying with her for more than two minutes before I got a proper look at her face. In the closest frame there was a smooth space between the antennae that looked wrong.

I went back to the macro photographs. A brush of fine hairs swept up the forehead. A second set swept down over the mouth. I combed both into the model and gave the eye a surface of small, individually curved facets.

Look at the shape of the white reflection as it crosses the black eye. It has a texture of its own now.""",
        ('portrait-first', 'portrait-second'),
        'Frame 2,955, before and after the new brow and the faceted eyes.',
        'compare',
        'camera/ladder',
    ),
    Entry(
        'orange',
        '12:47',
        'The danger of a beautiful mess',
        """I let a whole flower come apart in the wind. It made a glorious mess. Somewhere in the middle of it, several petals were passing straight through the heroine.

I moved the petals out of her flight path, then put one back in front of the lens for two frames. A near miss has to take something away from you, even if it’s only the view.

Eight exposed notes of violin follow. I wanted the simplest picture in the film there. One black shape, the sun, a very fine edge of gold.""",
        ('petals-first', 'petals-second'),
        'Two takes of the burst at frame 3,399. In the second, the opening in the petals gives her a way through.',
        'compare',
        'camera/eclipse',
    ),
    Entry(
        'repairs',
        '13:39',
        'What the splash cost',
        """I was still working on the wing that takes the hit. I had bent it rather well. Unfortunately the vein along its leading edge had grown by three per cent in the process. I made the membrane follow the curve of that vein. Its length now varies by about three tenths of one per cent.

Then I went back to the shot that started the day. In the workprint the second drop was already falling. I wanted to see what had set it off.

In the final take you can follow a narrow thread of water up to a second leaf. The first impact shakes it loose. It stretches, breaks and rounds itself into a lens.""",
        ('neck-first', 'neck-second'),
        'Frame 2,627. Watch the top of the drop on the right. Its volume changes by just 0.184 per cent as the neck pulls away.',
        'compare',
        'camera/coronet',
    ),
    Entry(
        'print',
        '16:32',
        'One last run',
        """I had been watching this garden in pieces all day. I knew exactly what happened to one claw, one wingtip, one thread of water. Now I had to see if I still cared about the bee.

The final print ran for three minutes. Every frame had a partner in the camera roll and every second of the sound was accounted for. I watched the first few seconds again.

The part I’d keep if I could only keep one thing happens very quietly, close to the ground. I’ll leave you to find it.""",
        ('black',),
        'The last eight notes. The next shot runs all the way through the end of the film without a cut.',
        'plate',
        'watch',
    ),
)

AFTER = (
    Entry(
        'fern',
        '10:49',
        'The view from the doorstep',
        """At garden height the fern looked just right. At the height of a bumblebee it took up the entire screen. The first picture here really is the landing. The camera is inside a plant.

I went through the shot tracing sightlines between the lens, the bee and the soil. The fern moved, then a few smaller plants. I had to find somewhere for each foot to go on the uneven ground. She walks in alternating sets of three.

For a long time this was how it ended. She came home, folded her wings and walked into a hole.""",
        ('fern', 'clearing'),
        'Frame 3,878. A small rearrangement of the planting gave us back the entire landing.',
        'compare',
    ),
    Entry(
        'answer',
        '12:58',
        'Someone at home',
        """I put a second worker just inside the dark. She could have come running out. I liked her better when she stayed where she was and reached.

In the first try the edge of the tunnel hid her face. I brought her a little closer to the light and let one feeler find the other. In the saved animation the tips come within five thousandths of a millimetre of each other for four frames.

There are two short buzzes under the last of the room sound. That is the whole conversation.""",
        ('door-first', 'door-second'),
        'The same four-frame greeting on two successive versions of the doorstep. Look to the left of the opening.',
        'compare',
        'camera/haven',
    ),
    Entry(
        'distance',
        '13:17',
        'How far is home?',
        """The camera leaves them and doubles back. For a moment there is a single orange flower, the right way up this time. It was in the bead on her coat at the start.

Keep following the iron arch from the waterfall. It turns into the leg of an ordinary garden bench. The lavender is at the other end. I measured from the lavender to the entrance to the nest, horizontally across the set.

The answer came back in millimetres. 1,828.8. The length of the gap between those two places, with all her dives and detours taken out, is exactly six feet.""",
        ('glass', 'flower'),
        'From the first bead to the last flower. The move back to human scale takes 735 frames, including the closing title.',
        'pair',
    ),
    Entry(
        'tea',
        '13:33',
        'Four drops of tea',
        """The first four notes had already moved the lavender and brought down the grass. I wondered if they would fit in the cup.

I took the spaces between Harrison’s opening attacks. One second and twelve hundredths. One and nine. One and seven. Then I put four drops of rain into the tea at exactly those intervals. The china has the same faint ring each time. The bubbles sing G, F, E flat and D, two octaves up.

There is one last, lower plonk in the watering can. I couldn’t quite bring myself to let the orchestra have the last word.""",
        ('garden',),
        'The third drop arrives as a loose floret touches the tea. The fourth carries on into the title.',
        'plate',
        'listen/tea',
    ),
)

# A picture story for a different reading speed from the production notes.
STORY = (
    (
        'glass',
        'In the morning, the marigold was the right way up.',
        'An orange flower hangs upside down inside a bead.',
    ),
    (
        'hair',
        'Now she was carrying it home on a single hair.',
        'The little lens rests on a forest of yellow hairs.',
    ),
    (
        'flight',
        'She had packed a little of the morning against each knee.',
        'A bumblebee carries two full orange pollen baskets.',
    ),
    (
        'bend',
        'Four purple towers stood between her and home.\nOne. Two. Three. Down came the fourth.',
        'Rain slants across a lane of bending lavender.',
    ),
    (
        'web',
        'She went by the washing line. Somebody had hung up all the rain.',
        'Round beads hang from the curved strands of a web.',
    ),
    (
        'grain',
        'A grain of gold slipped out.\nFor a while it had the whole sky to itself.',
        'A spiny grain of pollen, alone against orange and blue.',
    ),
    (
        'grip',
        'She caught the garden by the tip of a toe.\nThe garden let go.',
        'One small claw touches a shining green leaf.',
    ),
    (
        'double',
        'A bee coming up from the bottom of a pond\nwas every bit as surprised as she was.',
        'The worker skims the puddle, almost touching her reflection.',
    ),
    (
        'cloud',
        'She flew through a hundred tiny umbrellas.\nEvery one was going the wrong way.',
        'White dandelion seeds blow past the bee.',
    ),
    (
        'snap',
        'A raindrop broke wide open.\nFor half a heartbeat there was a door in it.',
        'She rises out of a crown of water.',
    ),
    (
        'burst',
        'And then the whole afternoon came loose.',
        'Orange petals tumble through the sky around her.',
    ),
    (
        'black',
        'For the length of one small shadow,\nthe sun came out.',
        'A bright rim of light traces her outline.',
    ),
    (
        'touch',
        'At the door, a question so quiet you had to touch it to hear.\nIs that you?',
        'Two bees meet at the entrance to a tunnel.',
    ),
    (
        'garden',
        'All the way from the lavender to the far end of the bench.\nSix feet. All the way home.',
        'A garden bench, lavender at the left, marigolds and a nest at the right.',
    ),
)
