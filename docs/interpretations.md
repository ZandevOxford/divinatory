# Interpretations

A draw from a deck, or a cast, can come with what the tradition says it means. The texts are from
four public-domain books, one for each kind of divination that has one, and are given word for
word as printed. Nothing here is a modern reading or a paraphrase, and nothing is written by this
package.

Interpretations are off unless asked for, because they make a result much longer:

* `deal`, `random` and `secure_random` take `interpret: true` with a `deck` of `tarot`,
  `cards` or `cards-jokers`. Each value then has an `interpretation`, holding each book's text
  for that item under the book's key.
* `cast` takes `interpret: true` for any method. For the I Ching, the primary hexagram carries
  its judgement and the text of each changing line, and the relating hexagram its judgement.
  When all six lines of hexagram 1 or 2 change, the reading also includes the text on all the
  lines together. In a geomantic chart, every figure carries its signification.
* `interpret` looks up the texts for any item, such as `{"of": "iching", "item": "15"}`, or
  describes the books when `item` is left out.

A result with interpretations also has `sources`, which credits each book, says where its text
was read from, and explains what each field of its entries holds. There are no interpretations
for runes, dice, the coin or a caller's own items. Asking for them is refused rather
than answered with nothing.

- [The books](#the-books)
  - [Tarot: Waite](#tarot-waite)
  - [Playing cards: Foli](#playing-cards-foli)
  - [I Ching: Legge](#i-ching-legge)
  - [Geomancy: Hartmann](#geomancy-hartmann)
- [How the texts were made](#how-the-texts-were-made)
- [What was left out](#what-was-left-out)

## The books

Every book here is in the public domain under the rule of the author's life plus 70 years, as
well as in the United States. The file for each book in `src/divinatory/data/interpretations`
records the edition, the scan the text was read from, and the reason it is free to use.

### Tarot: Waite

Arthur Edward Waite, *The Pictorial Key to the Tarot* (William Rider & Son, London, 1910). The
text is taken from the 1922 reprint, using the scan on
[Wikimedia Commons](https://commons.wikimedia.org/wiki/File:The_Pictorial_Key_to_the_Tarot.pdf).
Waite died in 1942.

The source key is `waite`. Every card has a `meaning` and, except the Two of Cups, a
`reversed` meaning, both from Part III. The minor arcana also have Waite's description of the
`picture`, and the `additional` meanings he gives in § 4, with `additional_reversed` where he
gives one. Waite numbers Fortitude 8 and Justice 11, as the deck does. Where his name for a trump
differs from the deck's, it is given as `waite_title`.

### Playing cards: Foli

"P. R. S. Foli", *Fortune-Telling by Cards* (Diehl, Landau & Pettit, New York, 1900), from the
Boston Public Library's copy on the
[Internet Archive](https://archive.org/details/fortunetellingby00foli). Foli is a pseudonym. It
has been attributed to the publisher Sir Arthur Pearson, who died in 1921, but that is not
certain, so the book is credited to Foli. Its copyright has run out on either account.

The source key is `foli`. Every card of the 52 has its `meaning` in a full pack, from Chapter
II. Foli gives no reversed meanings for a full pack. The sevens to the aces also have the
meanings from Chapter III, for the reduced pack of 32: `selected_pack` (upright) and
`selected_pack_reversed`. Foli writes each pair as one sentence, and it is split at his
"; reversed,".

Foli says nothing about the jokers, so in `cards-jokers` each joker has only a `note`, which is
this package's and not his: "Foli gives no reading of the jokers. In card games a joker is
commonly a wild card, standing for any card." It is the one text in these sources that no book
printed.

### I Ching: Legge

James Legge, *The Yî King*, The Sacred Books of the East, vol. XVI (Clarendon Press, Oxford,
1882), from the University of Michigan's copy as scanned for
[Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Sacred_Books_of_the_East_-_Volume_16.djvu).
Legge died in 1897.

The source key is `legge`, and items are hexagram numbers. Each hexagram has king Wăn's
`judgement` on the whole figure, and the duke of Kâu's `lines`, from the first (lowest) to the
sixth. Hexagrams 1 and 2 have a seventh line, on all the lines together. This is the Text only,
without Legge's notes or the Appendixes. Legge marks some sounds with an italic letter, which is
written between asterisks, as in markdown, and he writes another with a black-letter Z, given as
ℨ. The hexagram names elsewhere in the package follow the same spelling, from his contents.

### Geomancy: Hartmann

Franz Hartmann, *The Principles of Astrological Geomancy* (Theosophical Publishing Company,
London, 1889), from the Wellcome Collection's
[scan](https://wellcomecollection.org/works/wstezbaf), which it marks as public domain. Hartmann
died in 1912.

The source key is `hartmann`. Each figure has its `signification` from pp. 32–33: what it means,
whether it is good or bad, and its planet, element, zodiacal sign and number. The planetary and
zodiacal signs are given as Unicode symbols. The source also gives, as `general`, Hartmann's
rules for figures made from good and bad ones, and for the witnesses and the judge.

## How the texts were made

Every text was read from a scan of the edition named. A transcription was never taken as the
source on its own.

* **Waite** comes from the Wikisource transcription, which has been proofread twice against the
  same scan. It was then compared word by word with a separate OCR of the scan, and every
  difference was read on the scan by eye. Two errors in the transcription were corrected.
* **Legge** was read by OCR. It was checked against a second OCR, and, for hexagrams 1 to 32,
  against the Wikisource transcription. Every difference, every proper name, every accented
  letter and every italic letter was read on the scan by eye. The Wikisource text has two errors
  that are not followed here.
* **Hartmann** and **Foli** were transcribed by eye from the scan, then compared word by word
  with OCRs of it.

The texts keep their misprints, such as Waite's "total loss though lawsuit" and Hartmann's "and
it number 7". The one change is in Foli, where a broken letter in "orrespondence" is given as
"correspondence". Each source's `transcription` note says what was changed.

## What was left out

* **Runes** have no interpretation. The Old English Rune Poem is in the public domain, but the
  usual translation is not under life plus 70 years. The poem also does not cover the Elder
  Futhark one rune for one.
* From Legge, his notes and the Appendixes.
* From Hartmann, his meanings of each figure in each of the twelve houses of an astrological
  figure, and his appendix of 2,048 answers.
* From Foli, his "Short Table" of cards grouped by theme, and the meanings he gives cards in
  combination.
