# HyperTalk in RandomCard

This is the reference for HyperTalk as RandomCard runs it: the language of
HyperCard 2.4.1, the old externals (XCMDs and XFCNs) now built in, and what
RandomCard adds. Every example in a `hypertalk` block is parsed by
RandomCard's own parser in the tests, so they're all real.

- What HyperCard 2.4.1 had that RandomCard still lacks is in
  [COMPLIANCE.md](COMPLIANCE.md), item by item.
- Every external found in old stacks, and what became of it, is in
  [XCMDS.md](XCMDS.md).
- The Tour (the stack RandomCard opens with) has a working example of nearly
  everything here: choose the Button tool and double-click a button to read
  its script.

Apple's own manual, the *HyperCard Script Language Guide* (1996), is still
the fullest description of the language. Where this page and the Guide
differ, the "Differences from HyperCard" section says why.

## Contents

1. [Scripts and handlers](#scripts-and-handlers)
2. [Values](#values)
3. [Expressions and operators](#expressions-and-operators)
4. [Chunks](#chunks)
5. [Objects](#objects)
6. [Commands](#commands)
7. [Functions](#functions)
8. [Properties](#properties)
9. [System messages](#system-messages)
10. [Movies](#movies)
11. [Pictures](#pictures)
12. [Old externals, built in](#old-externals-built-in)
13. [RandomCard's additions](#randomcards-additions)
14. [Differences from HyperCard](#differences-from-hypercard)

## Scripts and handlers

Every object (stack, background, card, button, field) has a script. A
script holds **handlers**: a message handler runs when its object gets that
message, and a function handler answers a call.

```hypertalk
on mouseUp
  -- A comment runs to the end of the line.
  put "Hello" into field "Greeting"
end mouseUp

function double n
  return n * 2
end double

on greet who, greeting
  if greeting is empty then put "Hello" into greeting
  answer greeting & "," && who & "!"
end greet
```

A long line continues onto the next after `¬` (Option-Return on a Mac
keyboard; type `¬` or paste it elsewhere):

```hypertalk
on mouseUp
  answer "This line is long, so it" && ¬
    "goes on to the next."
end mouseUp
```

### The message path

A message goes first to its target (the button clicked, say), then to the
card, the background, the stack, any stacks in use (`start using`), the
Home stack, and finally RandomCard itself, which carries out built-in
commands. A handler stops the message unless it says `pass`:

```hypertalk
on openCard
  put the short name of this card into field "Title"
  pass openCard
end openCard
```

Built-in commands go through the path too, so a script can intercept them:

```hypertalk
on doMenu what
  if what is "Delete Card" then
    answer "Cards in this stack can't be deleted."
  else
    pass doMenu
  end if
end doMenu
```

### Control structures

```hypertalk
on mouseUp
  if the hilite of button "Sound" then beep

  if x > 10 then
    put "big" into size
  else if x > 5 then
    put "medium" into size
  else
    put "small" into size
  end if

  repeat 3 times
    beep
  end repeat
  repeat with i = 1 to 10
    add i to total
  end repeat
  repeat with i = 10 down to 1
    put i into field "Countdown"
  end repeat
  repeat while the mouse is down
    put the mouseLoc into field "Where"
  end repeat
  repeat until x > 100
    add 10 to x
  end repeat
  repeat forever
    if the shiftKey is down then exit repeat
    if the optionKey is down then next repeat
  end repeat
end mouseUp
```

- `exit repeat` leaves a loop, `next repeat` goes on to its next turn.
- `exit mouseUp` (the handler's name) leaves the handler; `exit to
  HyperCard` stops every handler running.
- `return value` answers a function call; in a message handler, it sets
  `the result`.
- `pass mouseUp` sends the message on along the path.

### Variables and parameters

A variable comes into being when something is put into it, and lasts until
its handler ends. `global` shares one between handlers and scripts, and
keeps it until RandomCard quits. Variables typed in the message box are
globals.

```hypertalk
on mouseUp
  global gScore
  put 0 into gScore
  put the params into everything
  put param(1) into first
  put the paramCount into howMany
end mouseUp
```

`it` is the variable `get`, `answer`, `ask`, `read` and the web commands put
their result in.

### send and do

```hypertalk
on mouseUp
  send "mouseUp" to button "OK"
  send "refresh" to card "Index"
  do "put 1 + 2 into x"
  put value("3 * 4") into y
end mouseUp
```

## Values

Everything in HyperTalk is text. A value is a number, a true-or-false
value, a point or a rectangle when it looks like one:

| Kind | Looks like | Test |
| --- | --- | --- |
| number | `42`, `-3.5`, `1e6` | `x is a number`, `x is an integer` |
| true or false | `true`, `false` | `x is a logical` |
| point | `10,20` | `x is a point` |
| rectangle | `10,20,110,80` (left, top, right, bottom) | `x is a rect` |
| date | `11/8/2026`, `Sunday, November 8, 2026` | `x is a date` |

Constants:

| Constant | Value |
| --- | --- |
| `empty` | the empty text |
| `return`, `lineFeed` | the end of a line |
| `space`, `tab`, `comma`, `colon`, `quote` | those characters |
| `formFeed` | the form feed character |
| `pi` | 3.14159265358979323846 |
| `true`, `false` | true and false |
| `zero` … `ten` | 0 to 10 |
| `up`, `down` | for the mouse and keys |

`the numberFormat` sets how numbers are written as text (`"0.00"` for two
decimal places; the default is `"0.######"`).

## Expressions and operators

From first to last in precedence:

| Operators | Meaning |
| --- | --- |
| `( )` | grouping |
| `-`, `not`, `there is a` | negation, logical not, whether an object exists |
| `^` | power |
| `*`, `/`, `div`, `mod` | times, divide, whole-number divide, remainder |
| `+`, `-` | add, subtract |
| `&`, `&&` | join text; `&&` puts a space between |
| `<`, `>`, `<=` (`≤`), `>=` (`≥`), `contains`, `is in`, `is not in`, `is within`, `is not within`, `is a`, `is not a` | comparing |
| `=`, `is`, `<>` (`≠`), `is not` | equal and not |
| `and` | both |
| `or` | either |

Comparisons ignore case. Text that looks like numbers compares as numbers.
Empty text is in nothing: `empty is in "abc"` is false. Dividing by zero
with `/` gives `INF` (or `-INF`, and `-NAN(000)` for `0/0`), as HyperCard
2.4.1's arithmetic did; `div` and `mod` by zero are errors.

```hypertalk
on mouseUp
  put (3 + 4) * 2 into a
  put 17 div 5 && 17 mod 5 into b
  put "Hyper" & "Card" into c
  if field "Name" contains "Atkinson" then beep
  if the mouseLoc is within the rect of button 1 then beep
  if there is a card "Index" then go to card "Index"
  if x is not a number then answer "Please type a number."
end mouseUp
```

## Chunks

Any text, whether in a field, a variable or the message box, can be taken
apart by **chunks**: characters, words (separated by spaces), items
(separated by `the itemDelimiter`, a comma unless set) and lines.

```hypertalk
on mouseUp
  put char 1 of "HyperCard" into initial
  put word 2 to 3 of field "Title" into middle
  put item 2 of "red,green,blue" into color
  put line 1 of field "Notes" into firstLine
  put the last word of line 3 of field 1 into lastWord
  put the number of lines of field "Notes" into count
  put word 2 of item 3 of line 4 of field 2 into deep
  set the itemDelimiter to tab
  put item 3 of line 2 of field "Table" into cell
end mouseUp
```

Ordinals work with any chunk or object: `first` … `tenth`, `last`,
`middle` (`mid`), `any`.

`put` places text **into**, **before** or **after** a chunk, and `delete`
removes one:

```hypertalk
on mouseUp
  put "Dr. " before word 1 of field "Name"
  put return & "Another line" after field "Notes"
  put "blue" into item 3 of colors
  delete line 1 of field "Notes"
  delete char 1 to 3 of x
end mouseUp
```

`offset(part, whole)` finds text, and chunk text names the chunk itself:
`the foundChunk` is text like `char 6 to 15 of card field 1`, and scripts
may use it anywhere a chunk goes (`select the foundChunk`).

A chunk of a field has text properties of its own (`the textStyle of word
2 of field 1`); a chunk of a variable is text, and when that text names
an object, a property goes to the object: with "card field 1,card field
2" in `fieldList`, `the scroll of last item of fieldList` is the scroll
of card field 2.

## Objects

| Object | Named by |
| --- | --- |
| stack | `stack "Addresses"`, `this stack` |
| background | `background "Main"`, `bkgnd 2`, `bg id 2390`, `this background` |
| card | `card "Index"`, `card 3`, `card id 4021`, `this card`, `next card`, `prev card`, `first card`, `recent card`, `any card`, `marked card 2`, `card 2 of background "People"` |
| button | `button "OK"`, `card button 2`, `bkgnd button id 5`, `btn 1` |
| field | `field "Notes"`, `card field 1`, `bkgnd field "Name"`, `fld id 7` |
| part | `part 3` (buttons and fields together, in order) |
| the message box | `the message box`, `msg` |
| image | `image "Poster"`, `card image 2`, `bkgnd image id 40` (see [Images](#images)) |
| a menu | `menu "Edit"`, `menuItem "Copy" of menu "Edit"`, `menu "Apple"` (HyperCard's Apple menu: its About item, which a stack can rename and give a `menuMsg`, and which answers to "About HyperCard..." as Quit RandomCard does to "Quit HyperCard"; RandomCard's application menu on a Mac, and the RandomCard menu elsewhere) |
| a window | `window "Prompt"`, `the card window` |

`me` is the object whose script is running; `the target` is the object the
message was first sent to. Buttons and fields are card parts unless named
`bkgnd`/`bg`/`background`, except that `field` alone means a background
field when the card has none by that name, as in HyperCard.

A field's text is its value: `put field "Name" into n`, `put n into field
"Name"`.

A name in quotes is always a name, even one that looks like a number:
`button "1200"` is the button named 1200. A number, or a variable or
expression that gives one, counts: `button 2`, `button x`, `button (1 + 1)`.
That's how HyperCard 2.4.1 decides.

Cards and parts of another stack are reached by naming it, without going
there: `put field "Phone" of card "Ann" of stack "Addresses" into p`, `set
the name of card 3 of stack "Notes" to "Done"`, `the number of cards of
stack "Addresses"`. The stack is loaded if it isn't open, and the current
stack stays current.

## Commands

| Command | Example |
| --- | --- |
| add, subtract, multiply, divide | `add 1 to field "Count"`, `divide total by 3` |
| answer | `answer "Save first?" with "Cancel" or "Save"`; the button clicked goes into `it` |
| answer file | `answer file "Open which picture?" of type "png"` |
| ask | `ask "Your name?" with "Bill"`; `ask password "Password:"` |
| ask file | `ask file "Save the report as:" with "Report.txt"` |
| beep | `beep`, `beep 3` |
| choose | `choose brush tool`, `choose browse tool` |
| click | `click at 100,200`, `click at the loc of button 1 with shiftKey` |
| close | `close file "Notes.txt"`, `close printing`, `close window "Prompt"`, `close window "Addresses"` (a stack's card window) |
| convert | `convert the date to seconds`, `convert x to dateItems` |
| create | `create menu "Tools"`, `create stack "New" with background "Main"` |
| debug | `debug checkpoint` (stops in the debugger at the next line) |
| delete | `delete line 2 of field 1`, `delete button "Old"`, `delete menu "Tools"`, `delete menuItem 2 of menu "Tools"` (HyperCard's own Tools menu is View ▸ Tools Palette here, so deleting it, as some old stacks do, does nothing) |
| dial | `dial "555-0187"` |
| disable, enable | `disable menuItem "Cut" of menu "Edit"`, `enable button "Next"` |
| do | `do "go to card" && n` |
| doMenu | `doMenu "New Card"` |
| drag | `drag from 10,10 to 100,100 with shiftKey` (paints with the current tool) |
| edit script | `edit script of button "OK"` |
| export paint | `export paint to file "Card.png"` |
| find | `find "Atkinson"`, `find whole "Bill Atkinson" in field "Name"`, `find chars "ink"`, `find word "card"`, `find string "per C"` |
| get | `get the name of this card` (into `it`) |
| go | `go to card "Index"`, `go next`, `go back`, `go home`, `go to stack "Addresses"`, `go to stack "Addresses" in a new window` |
| hide, show | `hide button "Secret"`, `show field 2 at 10,10`, `hide menuBar`, `show 5 cards` |
| import paint | `import paint from file "Frog.png"` |
| lock, unlock | `lock screen`, `unlock screen with dissolve`, `lock messages`, `unlock messages`, `lock recent` and `unlock recent` (cards visited stay off the Recent list); `lock error dialogs` sends errors to an errorDialog handler instead of a dialog |
| mark, unmark | `mark card 3`, `mark cards where field "Done" is true`, `unmark all cards` |
| open | `open file "Notes.txt"`, `open printing`, `open "Report.pdf"` (in its own program), `open url "https://…"` (in the browser) |
| palette | `palette "Tools", "330,110"`; `palette "Navigator"` is HyperCard's own, drawn by RandomCard, for stacks that don't have one |
| play | `play "boing"`, `play "harpsichord" tempo 200 "c4q e g c5h"`, `play stop` |
| record sound | `record sound "My Voice" for 3 seconds` records from the microphone into a sound the stack keeps, replacing one of that name, for `play "My Voice"`; without `for`, a dialog records until Stop is clicked. If it can't record (no microphone, or no permission), `the result` says why. RandomCard's own: HyperCard 2.4 recorded only from its Audio palette |
| pop, push | `push this card`, `pop card` |
| print | `print this card`, `print 5 cards`, `print field "Notes"`, `print "Hello"` |
| put | `put 3 into x`, `put "!" after field 1`, `put "Undo,-,Cut" into menu "Edit"` |
| read | `read from file "Notes.txt" until eof`, `read from file f for 10` |
| reset | `reset menuBar` |
| save | `save this stack`, `save this stack as "Copy"` |
| select | `select line 2 of field 1`, `select text of field "Name"`, `select button 1`, `select empty` |
| send | `send "update" to card "Index"`, `send "close" to window id 4302`; `send "doMenu Next" to HyperCard` runs the menu item itself, past any doMenu handler |
| set | `set the hilite of button 1 to true`, `set the textStyle of word 2 of field 1 to bold`, `set (theProperty) of window "Intro" to true` (a property named by an expression) |
| sort | `sort lines of field 1`, `sort items of x descending numeric`, `sort cards by field "Name"`, `sort cards of this background by the short name of this card` |
| speak | `speak "Hello"` |
| start using, stop using | `start using stack "Library"` |
| stop sound | `stop sound` (every channel) |
| type | `type "Hello"`; with `commandKey` (or `cmdKey`) it chooses that key's menu item, as typing it would: `type "c" with commandKey` copies, `type "+" with shiftKey, commandKey` brings the selected part to the front |
| visual effect | `visual effect dissolve slowly`, `visual effect iris open to black` |
| wait | `wait 2 seconds`, `wait 10 ticks`, `wait until the mouseClick`, `wait while the sound is not "done"` |
| write | `write field "Notes" to file "Notes.txt"` |

```hypertalk
on mouseUp
  answer "Save first?" with "Cancel" or "Save"
  if it is "Cancel" then exit mouseUp
  ask "What's your name?" with "Bill"
  if it is not empty then put it into field "Name"
  visual effect dissolve slowly
  go to next card
  find whole "Bill Atkinson" in field "Name"
  sort cards of this background by field "Name"
  open file "Notes.txt"
  write field "Notes" to file "Notes.txt"
  close file "Notes.txt"
  lock screen
  set the hilite of button 1 to true
  unlock screen with dissolve
end mouseUp
```

Visual effects: `dissolve`, `wipe` and `scroll` (`left`, `right`, `up`,
`down`), `barn door` and `iris` (`open`, `close`), `venetian blinds`,
`checkerboard`, `zoom` (`open`, `close`, `in`, `out`), `shrink` and
`stretch` (`to top`, `to center`, `to bottom`), `push` (and a direction),
`plain`, each `slowly`, `fast` or `very fast`, `to black`, `to white`,
`to gray`, `to inverse` or `to card`.

## Functions

A function is called with parentheses, `max(3, 7)`, or with `the`,
`the date`. Functions of one value may be written `the sqrt of 16`.

| Kind | Functions |
| --- | --- |
| Math | `abs`, `annuity`, `atan`, `average`, `compound`, `cos`, `exp`, `exp1`, `exp2`, `ln`, `ln1`, `log2`, `max`, `min`, `random`, `round`, `sin`, `sqrt`, `sum`, `tan`, `trunc` |
| Text | `charToNum`, `numToChar`, `length`, `offset`, `value`, `textWidth`, `urlEncode`, `urlDecode`, `formEncode`, `formDecode`, `base64Encode`, `base64Decode` |
| Time | `the date` (`short`, `long`, `abbrev`), `the time` (`long`), `the seconds`, `the ticks`, `the dateItems` |
| Mouse | `the mouse`, `the mouseClick`, `the mouseLoc`, `the mouseH`, `the mouseV`, `the clickLoc`, `the clickH`, `the clickV`, `the clickChunk`, `the clickLine`, `the clickText` |
| Keys | `the shiftKey`, `the optionKey`, `the commandKey` (`cmdKey`), `the controlKey`, `the keysDown` |
| Selection and finding | `the selectedText`, `the selectedChunk`, `the selectedLine`, `the selectedField`, `the selectedLoc`, `the foundText`, `the foundChunk`, `the foundLine`, `the foundField`, `the selectedButton of card family 1` |
| Handlers | `the params`, `the paramCount`, `param(n)`, `the result`, `the target`, `the destination` |
| Sound and speech | `the sound`, `the speech`, `the voices` |
| The system | `the version`, `the systemVersion`, `the screenRect` (the monitor the card window is on, from 0,0 at its top left, as are card window positions; a card window that size, with `hide titleBar`, fills it), `the diskSpace`, `the heapSpace`, `the tool`, `the menus`, `the stacks`, `the stacksInUse`, `the windows` |

```hypertalk
on mouseUp
  put random(6) into die
  put round(2.5) && trunc(-2.5) into rounded
  put the long date into today
  put the number of words of field 1 into count
  put charToNum("A") into code
  put offset("Card", "HyperCard") into where
  convert today to dateItems
  if the shiftKey is down then answer the clickText
end mouseUp
```

`the destination` is the path of the stack navigation is going to, while
it sends closeCard, closeBackground, closeStack and suspendStack, so a
stack can tidy up differently when it's leaving for another; at other
times it's the current stack's path. A stack without a file gives its name.

```hypertalk
on closeStack
  set the itemDelimiter to the pathSeparator
  if last item of the destination is not "Help Extras" then removeHelpMenu
end closeStack
```

`round` rounds a half to the even number, as HyperCard did: `round(2.5)`
is 2 and `round(3.5)` is 4. `random(n)` is a whole number from 1 to n.

## Properties

`the name of button 1`, `set the visible of field 2 to false`. Most work
on several kinds of object; `get`, `put` and `set` read and change them.

**Global:** `blindTyping`, `cursor`, `dialingTime`, `dialingVolume`, `dragSpeed`, `editBkgnd`,
`itemDelimiter`, `language`, `lockErrorDialogs`, `lockMessages`, `lockRecent`, `lockScreen`,
`messageWatcher`, `numberFormat`, `powerKeys`, `soundChannel`,
`soundVolume`, `textArrows`, `traceDelay`, `userLevel`, `userModify`,
`variableWatcher`, and the web's `httpHeaders`, `httpTimeout`,
`responseHeaders`, `responseStatus`, `responseTime`.

**Printing text:** `print "…"` sets its text in `printTextFont` (Geneva
to start), `printTextSize` (10), `printTextStyle` (plain),
`printTextAlign` (left) and `printTextHeight` (a third more than the
size, rounded down, unless set), with `printMargins` (left, top, right,
bottom, 0,0,0,0 to start) added to the page's own.

**Painting:** `brush`, `centered`, `filled`, `grid`, `lineSize`,
`multiple`, `multiSpace`, `pattern`, `polySides`, `textFont`, `textSize`,
`textStyle`, `textAlign`, `textHeight` (a third more than the size unless
set, and back to that when the size changes), and beyond HyperCard: color
(`penColor`, `brushColor`) and the spray can (`spraySize`,
`sprayDensity`).

**Stacks:** `name`, `size`, `freeSize`, `script`, `cantAbort`, `cantDelete`,
`cantModify`, `cantPeek`, `privateAccess`, `userLevel`, `version` (HyperCard's
five items: four versions, each `the long version`, then when the stack
last changed, in seconds).

**Backgrounds and cards:** `name`, `id`, `number`, `script`, `marked`,
`cantDelete`, `dontSearch`, `showPict`, `owner`, `rect`. A card's `rect`,
`width` and `height` are every card's: setting them resizes all the
cards in the stack, as Stack Info's Resize does.

**The card window:** `rect`, `loc`, `topLeft`, `left`, `top`, `right`,
`bottom`, `width`, `height`, `scroll` and `zoomed`, on screen. The card
window is never bigger than the card; smaller, it shows part of the card,
at its `scroll`, with scroll bars. Setting its `rect` moves and sizes it,
its `width` and `height` size it, and the rest move it. Setting `zoomed`
to true shows the whole card, centered on the screen, and false puts the
window back; moving or resizing it by hand makes it false.

```hypertalk
on madScroller -- from HyperCard's HyperTalk Reference
  put the rect of card window into theRect
  set the rect of card window to left of cd window, top of cd window, ¬
    left of cd window + 172, top of cd window + 64
  repeat 10 times
    set the scroll of card window to ¬
      random(width of this card), random(height of this card)
    wait 30
  end repeat
  set the rect of card window to theRect
end madScroller
```

**Buttons:** `name`, `id`, `number`, `partNumber`, `rect`, `loc`, `left`,
`top`, `right`, `bottom`, `width`, `height`, `topLeft`, `bottomRight`,
`visible`, `style` (`transparent`, `opaque`, `rectangle`, `roundRect`,
`shadow`, `checkBox`, `radioButton`, `standard`, `default`, `oval`,
`popup`, `slider`), `hilite`, `autoHilite`, `sharedHilite`, `family`, `showName`,
`enabled`, `icon`, `titleWidth`, `textFont`, `textSize`, `textStyle`,
`textAlign`, `textHeight`, `script`, `contents` (a popup's items, a
slider's value), a slider's `min`, `max` and `step`, and color:
`foreColor`, `backColor`, `borderColor`.

**Fields:** the button properties that apply, and `lockText`, `dontWrap`,
`autoTab`, `wideMargins`, `showLines`, `sharedText`, `dontSearch`,
`autoSelect`, `multipleLines`, `fixedLineHeight`, `scroll`, `style`
(`transparent`, `opaque`, `rectangle`, `shadow`, `scrolling`), `text`,
`selectedText`, `selectedLine`, `selectedChunk`, and RandomCard's
`dontSave`, `secureText` and `choices`.

**Chunks of a field:** `textFont`, `textSize`, `textStyle`, `foreColor`,
`textWidth`.

```hypertalk
on mouseUp
  set the loc of button "Ball" to 100,100
  set the textStyle of line 1 of field "Notes" to bold
  set the style of button 1 to roundRect
  put the rect of this card into r
  set the userLevel to 5
  set the soundChannel to 2
  if the hilite of button "Loud" then set the soundVolume to 7
end mouseUp
```

Menus have `name`, `enabled`, `checkMark`, `markChar`, `commandChar`
(`cmdChar`) and `menuMessage` (`menuMsg`); windows a script opens have
`loc`, `rect`, `visible` and, for text windows, `text`.

## System messages

RandomCard sends these as HyperCard did:

| When | Messages |
| --- | --- |
| The mouse | `mouseDown`, `mouseStillDown`, `mouseUp`, `mouseDoubleClick`, `mouseEnter`, `mouseWithin`, `mouseLeave` |
| Keys | `keyDown`, `arrowKey`, `functionKey`, `commandKeyDown`, `controlKey`, `returnKey`, `enterKey`, `tabKey`, `returnInField`, `enterInField` |
| Fields | `openField`, `closeField`, `exitField` |
| Going places | `openCard`, `closeCard`, `openBackground`, `closeBackground`, `openStack`, `closeStack`, `resumeStack`, `suspendStack` |
| The card window | `sizeWindow` and then `moveWindow`, when a script, Stack Info or the user resizes or moves it |
| Making and removing | `newCard`, `deleteCard`, `newBackground`, `deleteBackground`, `newButton`, `deleteButton`, `newField`, `deleteField`, `newStack`, `deleteStack` |
| RandomCard itself | `startUp`, `resume`, `suspend`, `quit`, `idle`, `help` |
| Menus and palettes | `doMenu`, `openPalette`, `closePalette` |
| Errors | `errorDialog message`, after `lock error dialogs` (or `set the lockErrorDialogs to true`): the error goes to the handler instead of a dialog, until the event is over |
| Sliders (RandomCard's own) | `sliderMoved`, `sliderChanged` |
| Movies | `openMovie`, `closeMovie`, `movieRateChanged`, `movieTimeChanged`, `mouseDownInMovie` (see [Movies](#movies)) |

A script can do what a key does by its name: `tabKey` (or `send tabKey
to HyperCard`) moves to the next unlocked field, background fields first,
with its text selected; `returnKey` and `enterKey` send the message box.

Built-in commands go through the message path too (`on go`, `on doMenu`,
`on find`), so a script can change or stop any of them.

```hypertalk
on keyDown theKey
  if theKey is a number then pass keyDown
  beep
end keyDown

on arrowKey direction
  if direction is "left" then go prev card
  else if direction is "right" then go next card
end arrowKey

on idle
  put the time into field "Clock"
  pass idle
end idle
```

## Movies

HyperCard 2.4 played QuickTime movies with Apple's Movie command, and
RandomCard plays today's movie files (MOV, MP4, M4V, MPEG) the same way,
with the system's own player: AVFoundation on macOS, Media Foundation on
Windows and GStreamer on Linux. macOS doesn't play MPEG-1 or MPEG-2.
Classic QuickTime movies, such as HyperCard 2.4's Simple Movie, play
where the system can decode their codecs (GStreamer can decode some, on
Linux); their own color tables are honored. Music tracks and QuickTime VR aren't played.

```hypertalk
Movie "Intro", "windoid", "card"
play movie "Intro"
set the rate of movie 1 to 2
put the currTime of movie 1 into field "Where"
send "rewind" to movie 1
close movie 1
```

`Movie file, style, location, visible, layer` opens a movie window. The
file is found as given, beside the stack, or in a folder beside it, with or
without its extension; with no name, a dialog asks for one. Errors go in
`the result`. `open movie "Intro"` is the same with the defaults.

A movie on the web plays from its address: `Movie
"https://example.com/videos/42"`. It streams, and can be played, paused
and moved through like a file. On a Mac, plain http works only on the
local network (a `.local` name or an address); elsewhere it must be https.
Its name is the last part of the address.

- **Style:** `windoid` (the default), `tallWindoid`, `plain`, `zoom`,
  `dialog`, `shadow`, `rect` or `borderLess`. Plain, zoom and tallWindoid
  windows show their name.
- **Location:** a point (the movie's top left on the card), a rect (the
  window, the movie stretched to fill it), `card` (the default: the middle
  of the card), or `document` (down and to the right of the card's corner).
- **Visible:** `visible` (the default) or `invisible`, to set properties
  before `show movie 1`.
- **Layer:** `floating` or `nonFloating`. Plain and zoom windows go with
  the card; the others float above it.

Movie windows are drawn in the card window, where scripts put them in card
coordinates, and stay open from card to card, as in HyperCard. Dropping a
movie file on the card window opens it in a plain window.

**Referring to movies.** `movie 1`, `movie "Intro"`, `movie id 1001`,
`first movie`, `last movie` and `any movie`, and the window by its name,
`window "Intro.mov"`. A name that isn't a window's is matched against the
movie files. `the number of movies` counts them. Named as a window, a
movie's rect is the window's on the card; named as a movie, it's the
movie's in its window.

**Commands.** `play movie`, `pause movie`, `rewind movie`, `close movie`,
`hide movie` and `show movie`, and the messages `send "play" to movie 1`,
`"pause"`, `"rewind"`, `"reverse"`, `"stepFwd"`, `"stepRev"`,
`"showPoster"`, `"resizeToMovie"`, `"select"` and `"close"`.

**Properties:**

| Property | |
| --- | --- |
| `rate` | 1 playing, 0 paused, below 0 backward, up to 5 either way |
| `currTime`, `duration`, `startTime`, `endTime` | Times in the `timeFormat`: `SystemTime` ("2,30" is 2 seconds and 30 ticks) or `MovieTime` (`the timeScale`, 600, to a second). The movie plays from `startTime` to `endTime` |
| `loop`, `loopIsPalindrome`, `closeOnFinish` | What happens at the end |
| `soundVolume`, `mute` | 256 is as recorded; muting makes it negative |
| `visible`, `the visible of controller of movie 1` | The window, and QuickTime's controller under the movie (`controllerVisible`, its old name). It's hidden at first |
| `badge`, `passMovieClick` | The badge that shows the controller when clicked, and clicks reaching the movie: a click pauses it, a double-click plays it |
| `rect`, `loc`, `topLeft`, `left`, `top`, `width`, ... | Where it is (see above) |
| `name`, `movie`, `id`, `number`, `owner` | A window's name can change; setting a window's `movie` puts another file in it |
| `scale` (`movieScale`), `matrix` | The movie's size in its window, as factors of its own: `"2,2"`, `"double"`, `"half,1"`, `"normal"`, `"fullscreen"`; its `matrix` is the same scale as QuickTime's 3×3 transform. `send "resizeToMovie"` fits the window to it |
| `defaultRect`, `preferredRate`, `preferredSoundVolume`, `timeScale`, `layer` | Read only |

`the version of QuickTime` is 3.0, as with HyperCard 2.4.1's QuickTime 3,
and `there is a movie "Intro"` whether one is open. `window id n` names
a movie, palette or picture window by its id: `send "resizeToMovie" to
window id wdID`.

Other QuickTime properties (`fastIdle`, `seeAllFrames`, `dontErase`,
`highQualityMode` and the like) keep what scripts set without doing
anything. `movieInfo(file)` gives a movie file's rect, duration and time
scale in its lines, as QuickTime Tools' movieInfo did.

**Messages** go to the current card: `openMovie name, id` and `closeMovie
name, id`; `movieRateChanged name, id, rate` when it plays, pauses or stops
at its end; `movieTimeChanged name, id, time` when the controller's slider
is let go; and `mouseDownInMovie name, id, where, time, "movie", id`.

## Pictures

`picture` shows a picture in a window of its own, as HyperCard 2's Picture
XCMD did: `picture name [, source [, style [, visible]]]`. The source is
`file` (the default: a PICT, MacPaint, PNG, JPEG, GIF or BMP file, as given,
beside the stack, or in a folder beside it), `resource` (one of the
stack's own pictures, by name or number) or `clipboard` (an image there).
With no name, the user chooses a file; canceling puts "cancel" in the
result. The window takes the picture's name and goes in the middle of the
card; a problem leaves the result starting "Couldn't display picture."

```hypertalk
on mouseUp
  picture "Rainbow", resource, windoid
  set the loc of window "Rainbow" to 60,130
  set the scale of window "Rainbow" to 1   -- twice the size
  set the zoom of window "Rainbow" to out  -- big enough to show it all
end mouseUp
```

**Styles:** `zoom` (the default) and `document` have a title bar with the
name and a close box (`zoom` adds a zoom box); `windoid` a thin bar;
`plain`, `rect`, `shadow`, `dialog`, `roundRect` and `borderless` only a
border, so only a script moves or closes them.

`open picture "Klee"` is `picture "Klee"`; `close picture "Klee"` or
`close picture 1` closes one, front first; `the number of pictures` counts
them, and `the windows` lists them.

| Property | |
| --- | --- |
| `loc`, `rect` | On the card, as other windows' |
| `globalLoc`, `globalRect` | On the screen |
| `scroll` | The part of the picture shown, from its top left, in the picture's pixels |
| `scale` | From -5 to 5: each step doubles or halves the picture |
| `zoom` | `out` to show the whole picture, as the screen allows; `in` to go back |
| `pictureWidth`, `pictureHeight` | The picture's own size (read only) |
| `owner` | "Picture" (read only) |
| `dithering` | Kept, and does nothing |

The rect and loc properties also take `cardScreen`, `largestScreen`,
`deepestScreen` and `mainScreen` (or `card`, `largest`, `deepest`,
`main`), which center the window on the screen the card window is on, a
rect also making it as big as the screen allows.

**Messages** go to the current card: `openPicture name, id` and
`closePicture name, id`; `mouseDownInPicture name, where` and
`mouseUpInPicture name, where`, with the point in the picture as if it
weren't scaled.

## Old externals, built in

HyperCard stacks extended the language with compiled externals, which no
longer run anywhere. RandomCard builds in the ones stacks depend on, by
their old names, so those stacks run unchanged; a few with prefixed names
(`KrsNewMenu`) are updated in our copies instead, by fix steps. Most are
also reachable through ordinary HyperTalk, given in the second column.
[XCMDS.md](XCMDS.md) lists every one found, with what it did and what
became of it.

| External | Built in as |
| --- | --- |
| AddColor (HyperCard 2.2–2.4's Color Tools) | `addColor` with all its functions: `colorCard`, `colorButton`, `addButton`, `addRect`, `addPict`, `getObjectClicked`, `moveToFront` and the rest |
| FileExists | `there is a file "Notes.txt"` |
| FileName, FilePath, FileN | `answer file` |
| FolderName, SelectDir, FolderPath | a dialog for choosing a folder |
| SFPutFile, NewFileName, FullSFPut | `ask file` |
| SysPrefs | the preferences file's path (in RandomCard's settings folder) |
| Dialog | `answer` |
| ListSelect | a list dialog for choosing lines |
| CopyRes, ResRemove, EditResource (Apple's Power Tools) | copy a stack's icon, sound, palette, picture or song to another stack, remove one, or rename and renumber one: `CopyRes "ICON", 128, "", "Other Stack"` (an empty name is this stack); problems go in the result |
| Resources (Apple's Power Tools) | a stack's icons, sounds, palettes, pictures and songs, as the resources they were: `Resources(line 1 of the stacks)` gives "ICON 128 128 Star" a line |
| ShowList (Apple's Power Tools) | the same list dialog with up to four named buttons: `get showList(lines, prompt, multiSelect, typingSelect, "OK,Cancel^", hilitedLine)` answers the button, then the chosen lines' numbers |
| PopUpMenu, PopMenu | a popup menu at a point |
| Prompt | a "please wait" window: `Prompt 1, "Working…"` and `Prompt 3` |
| TEXWindow | a text window |
| Dialoger, dChanger, dContents (the Developer Info Assistant, Tools Advisor) | dialogs from the stack's own DLOG and DITL resources: `put Dialoger("Find" & return & "on FindHits", "4◊userList Geneva,12" & return & names) into r` shows one; each item's value comes back a line each (a closing button's name, a check box's true or false, a list's chosen line). A hit handler, sent to the card with the dialog and the item, can change it while it's open with `dChanger dialog, "4◊add" & return & "Carol"` and read it with `dContents(dialog, 4, "all")`; `"float"` keeps one open beside the card |
| Texas, WindIsTexas, FrontIfTexas (Apple's Developer Info Assistant) | windows of messages: `Texas "Thread", text, "Disc"` shows a thread one message at a time, with arrows, a pop-up and Reply (texasReplyMsg name); `"Send"` a message with Send (texasSendMsg(name, from)) and its enclosure; `"feed"` text to write. `the messageName`, `messageList`, `whole`, `enclosure` and `style of window`, and `set the newMessage of window` to add one; closing sends texasClose name, from |
| TNPict | the [picture](#pictures) window, as a document window |
| SelectLineXCMD | `select line … of field` |
| ZoomRect | `zoomRect rect1, rect2`: the Finder's zoom |
| PrintOut | `print` with text settings |
| StringWidth | `textWidth` |
| ProgressWindoid | a progress window |
| GeneralPalette, FieldPalette, StackTemplatePal (Apple's Art Bits, Background Art, Power Tools and Stack Templates) | palettes from a picture the stack carries by that name: `GeneralPalette "Categories", left, top`, then `hide`, `show` and `close window "GeneralPalette"`; closing sends `paletteDismiss` |
| MakeSendMe4, MakeSendMe5 | a new message in the user's mail program |
| GetVol | the mounted volumes |
| FileCopy, EraseFile, FullMove, FullRename, GetDir, GetFInfo, GetBootVol, GetSysFolder, LeafName | files and folders (Frédéric Rinaldi's collection) |
| LineCount, FullSort, DateSort, GetPassword, GetMode, Switch, CapsLock, ClipInfo, ATalkZones, GlobalList, WindName, MacType | text, sorting and system details (Rinaldi) |
| Mousoid, Infoid, Promptoid, Notification | small floating windows (Rinaldi) |
| SendPS | PostScript, opened in the system's viewer to print |
| GetDocs, GetCreator | HyperCard 1.2's Documents stack |
| PlayMOD | songs: `play "Title Music"`, `play stop "Title Music"` |
| Movie, movieInfo (HyperCard 2.4's QuickTime Tools) | [movies](#movies) |
| Main | ROT13, the Technical Notes stacks' easter egg |
| upper, lower | text in upper or lower case: `upper("Wake me")` is "WAKE ME" |
| GetDblTime | the longest wait between a double-click's two clicks, in ticks (18, for 0.3 seconds) |
| FullBalloons | Balloon Help on and off (`fullBalloons isOn` puts it in the result), and a hint balloon of the script's own: `fullBalloons showDirect, "Type your name here.", "120,62"` until `fullBalloons remove` or the pointer leaves the part |
| Fade | `fade in, 3` darkens the screen to black over 0.3 seconds, so a script can change things unseen; `fade out, 7` brings it back |
| TDWindow | a field's text in a window of its own, to read: `TDWindow "field About", "field", "40,60,600,400", "About"` |
| maxDepth | `maxDepth()` is 32, the bits a pixel of today's screens, so stacks that color themselves on a color screen do |
| ColorizeHC | `colorizeHC "colorfill", "0,0,512,342", "1,65535,15635"` colors a rectangle of the card, as AddColor does; `colorizeHC "erase"` takes the colors away |
| DeskCover | `deskCover on, black` fills the screen, the card centered on black (or `white` or `gray`), hiding everything else; `deskCover off` brings the window back |
| SystemFolder | the folder where settings go, as GetSysFolder |
| SetMode, SetFInfo, TextRes, ResText, RInstall | stubs: screen modes, Mac file types and resource forks, which today's systems don't have |
| BoardInfo, INITFinder, SpinAbout, SwitchXRoo | stubs: Mac details that mean nothing today, answered harmlessly |

```hypertalk
on mouseUp
  if there is a file "Notes.txt" then answer "Found it."
  Prompt 1, "Counting the lines…"
  put LineCount("card field 1") into n
  Prompt 3
  put Switch("red,green,blue") into asLines
  zoomRect "0,0,10,10", "100,100,300,200"
end mouseUp
```

## RandomCard's additions

These go beyond HyperCard 2.4.1. Where HyperCard had a name for something,
RandomCard uses it.

### The web: REST and JSON

New to web services? [WEB_GUIDE.md](WEB_GUIDE.md) walks through them
by example, from a first request to signing in with OAuth.

```hypertalk
on mouseUp
  put url "https://api.chucknorris.io/jokes/random" into reply
  if the result is not empty then
    answer "That didn't work:" && the result
    exit mouseUp
  end if
  put key "value" of json reply into field "Joke"

  set the httpHeaders to "Accept: application/json"
  set the httpTimeout to 10
  set key "name" of json body to "Ada"
  post body to url "https://httpbin.org/post"
  put the responseStatus && the responseTime into field "Status"

  load url "https://httpbin.org/get" with message "gotData"
end mouseUp

on gotData theURL, reply
  put the pretty of json reply into field "Reply"
end gotData
```

- **Requests:** `put url U into x` and `get url U` (GET); `post B to url U`,
  `put B to url U`, `patch B to url U`, `query B to url U` (the IETF QUERY
  method), `delete url U`, and `request M [with B] to url U` for any
  method. The reply goes into `it`, and `the result` is empty when it
  worked, else the status ("404 Not Found") or what went wrong.
- **Without waiting:** `with message "gotData"` after any of them (or `load
  url U with message …`): the handler goes on, and the message comes back
  to the same object with the URL and the reply.
- **A page in the browser:** `open url "https://api.nasa.gov"` opens it in
  the user's own web browser, for reading, not fetching. Only http and https
  addresses open, so a stack can't run programs or open the user's files
  this way; anything else leaves the reason in `the result`.
- **Settings and answers:** `the httpHeaders`, `the httpTimeout`, `the
  responseHeaders`, `the responseStatus`, `the responseTime` (in
  milliseconds).
- **JSON:** `key "name" of json x`, `element 2 of json x` (from 1, or
  `last`), nested (`key "city" of key "address" of json x`); `the keys of
  json x` and `the elements of json x`, one a line; `the number of elements
  of json x`; `the pretty of json x`, laid out a key a line (text that
  isn't JSON comes back as it is, with `the result` saying what's wrong and
  where, so a script can check what was typed). `set key "name" of json x
  to "Ada"` builds and changes JSON in a variable or field.
- **Encoding:** `urlEncode`, `urlDecode`, `formEncode`, `formDecode`, and
  `base64Encode` and `base64Decode` (RFC 4648, of the text's UTF-8;
  decoding takes it with or without padding, and gives empty for what
  isn't Base64).

#### Connections: each person's own settings

A stack is an application people share, and each person who uses it brings
their own server, user name or key. A stack names the services it talks to
in Stack Info ▸ Connections…: each **connection** has a name, a
description, and a **type** that decides its settings and how each request
signs in:

| Type | Settings | Each request carries |
|---|---|---|
| None | URL | nothing more |
| Key | URL, Key, Send as (Bearer, Header or Query), Key name | `Authorization: Bearer` (RFC 6750), the header named, or the query parameter named |
| Basic | URL, User name, Password | `Authorization: Basic` (RFC 7617) |
| OAuth | URL, Grant (Password or Authorization code), Provider URL, Token URL, Authorization URL, Client ID, Client secret, Scopes | `Authorization: Bearer` with its access token (RFC 6749, RFC 6750), once it's signed in |

For every setting, the type included, the author says who gives it:
**Fixed** (the author's value, for everyone), **Default** (the author's
value, which each person may change) or **Open** (each person gives it).
Secrets (Key, Password, Client secret) are always each person's own. With
the type open, the same stack serves an open server for one person and
Basic for another. A connection can also have settings of the author's
own, and headers sent on every request under its URL (`Accept`, a
version header), each a fixed value or a setting's.

Every connection also has a **Headers** setting, given like any other:
lines of `Name: value`, as `the httpHeaders` has them, sent on every
request under its URL, such as `X-Client-App: RandomCard`. A header's
value can hold dynamic values, made afresh for each request, named as
Postman names them: `{{$guid}}` and `{{$randomUUID}}` (a random UUID, RFC
9562 version 4), `{{$timestamp}}` (Unix time in seconds) and
`{{$randomInt}}` (0 to 1000), so `X-Request-Id: {{$guid}}` sends a new id
each time. Setting Headers refuses a line that isn't `Name: value`, a name
that isn't a token (RFC 9110) and a dynamic value it doesn't know.

**Types are helpers, not rules.** Any header can go in Headers or in `the
httpHeaders`, `Authorization` too, and nothing a script or a connection
sends is taken away: if a stack sends its own `Authorization` and its
connection's type sends one as well, both go. A stack that signs in a way
no type covers uses type None and makes the header itself, with
`base64Encode` for Basic: `set the httpHeaders to "Authorization: Basic"
&& base64Encode(user & ":" & password)`. A body sent without a
Content-Type, from the script or the connection, goes as
`application/json` when it's JSON and `text/plain; charset=utf-8`
otherwise.

```hypertalk
on mouseUp
  post body to url "/graphql" with connection "VideoDB"
  put url "/videos/12" with connection "VideoDB" into reply
  put setting "URL" of connection "VideoDB" into field "Server"
  set setting "URL" of connection "VideoDB" to "videos.local:9090"
  set setting "Type" of connection "VideoDB" to "Basic"
end mouseUp
```

- **`with connection "X"`** after `url` and on every request (`post`, `put
  … to url`, `patch`, `query`, `delete url`, `request`, `load url`), with
  or before `with message`. A path is joined to the connection's URL, its
  base (`https://host.com/videodb` and `/movies/12` send
  `https://host.com/videodb/movies/12`); a full address is used as it is.
- **`setting "Y" of connection "X"`** reads a person's value, or the
  author's. A URL always comes with its scheme: https, or http for this
  computer (`localhost`, `127.0.0.1`, `[::1]`). While the type is open, a
  script can name any type's settings; once it's fixed, only its own.
- **`set setting "Y" of connection "X" to V`** saves one for this person;
  `empty` goes back to the author's. A secret can be set, and read only
  when the connection's **Scripts read secrets** setting is Yes (it's No
  until the author or a script says otherwise), for a stack that signs
  requests its own way.
  A value refused (a fixed setting, or not one of a choice's values) leaves
  the script running, with `the result` saying why.
- **What a user gives is kept as the connection's Remember says:**
  - **This session** (a new connection's default): in memory, and
    forgotten when the stack closes, as a web page's session storage is
    when its tab closes: values, secrets and tokens alike. None of it is
    written to the stack's file, and the next time the user gives it
    again.
  - **On this computer:** values are saved in the stack, in each
    person's copy, as an address book's are; secrets and tokens go in the
    system's secure store (the Keychain, Credential Manager, or the
    Secret Service), named by the stack, the connection and the setting,
    never in the stack. A connection declared before Remember existed
    keeps them this way. With no secure store, a secret lasts until
    RandomCard quits, and `the result` says so.

  The author's own values are always in the stack.

  Changing Remember moves what's kept already: `set setting "Remember" of
  connection "X" to "On this computer"` is a "Keep me signed in" box.
- **Setting up is the stack's own:** RandomCard has no setup form. A
  request on a connection that isn't set up isn't sent: `it` is empty and
  `the result` says what's needed ("Connection "VideoDB" isn't set up: it
  needs Password"), for the stack to show its own settings card. A
  connection the stack doesn't name is a script error.
- **`the connections`** lists the stack's connections, a line each.
  **`create connection "videodb-basic"`** adds one (its type a default of
  None, its URL open), and **`delete connection "videodb-basic"`**
  removes it and forgets its secrets: enough for a stack's own editor,
  where each server is a connection and the stack chooses which it uses.
- **Signing in:** scripts never see what the type adds, not even in a `with
  message` handler's URL. It goes with every request under the
  connection's URL (same scheme, host, port, and a path at or below it),
  whether the script names the connection or not, pictures and movies
  included (Linux and Mac, so far), and nowhere else. A request that names
  its connection is signed by that one, so several connections can share
  a server; otherwise the one whose URL fits closest signs it. A request
  that carries it doesn't follow redirects: `the result` is the 3xx, and the
  script decides. Over plain http a sign-in goes only to this computer and
  the local network (`localhost`, `.local` names, private addresses);
  elsewhere the request isn't sent and `the result` says why, unless the
  connection's **Sign in over http** setting is Anywhere (it's Local
  network only until the author or a script says otherwise), for a server
  that only speaks http.

##### OAuth

An OAuth connection gets its tokens from a provider (Keycloak, Okta, a
service's own), and the stack never touches them:

```hypertalk
on mouseUp
  sign in connection "VideoDB" as field "User" with password field "Password"
  if the result is not empty then answer the result -- "Invalid user credentials"
  put url "/api/me" with connection "VideoDB" into me
end mouseUp
```

- **Provider URL** is the provider, the issuer in OpenID Connect
  (`https://login.example.com/realms/movies`): its token URL and sign-in
  page are found from its `/.well-known/openid-configuration`. **Token
  URL** and **Authorization URL** are for a provider with no discovery
  document. **Client ID** is the app's, from
  the provider; **Client secret** only for a confidential client (it signs
  in with Basic, RFC 6749 §2.3.1). **Scopes** go as they're given:
  `offline_access` asks for a refresh token that outlives the session.
- **`sign in connection "X" as user with password pw`** uses the Password
  grant (RFC 6749 §4.3). The user name and password are the stack's own,
  wherever it keeps them: RandomCard sends them to the provider once and
  keeps only the tokens, for as long as the connection's Remember says:
  until the stack closes, or on this computer, so a stack stays signed in
  after RandomCard quits. `the result` is empty when it worked, else the
  provider's words.
- **`sign in connection "X"`,** with the **Authorization code** grant
  (RFC 6749 §4.1), opens the provider's sign-in page in the system's own
  browser, where the user signs in however the provider asks (a password,
  a passkey, a second factor); the stack never sees any of it. The
  provider sends the browser back to RandomCard, listening once on
  `127.0.0.1` on a port of its own, so the provider's client must allow
  the redirect `http://127.0.0.1/*`. PKCE (RFC 7636, S256) keeps a code
  that leaks from being of any use. The script waits, as it does for
  `answer`: Command-period stops it, and after 5 minutes `the result`
  says the sign-in took too long. A provider that refuses the redirect
  shows its error in the browser and never comes back, so the user stops
  the wait.
- **`sign out connection "X"`** forgets its tokens.
- **Tokens look after themselves:** an access token about to expire (within
  30 seconds) is refreshed before a request goes, and a request refused
  with 401 anyway gets one fresh token and one retry. When the refresh
  token is refused too, the request isn't sent, and `the result` says the
  connection isn't signed in, for the stack to sign in again.
- **`setting "Signed in" of connection "X"`** is true or false, and
  **`setting "Token expires"`** is when the access token expires, counted
  as `the seconds` counts. **Access token** and **Refresh token** are
  secrets: readable when Scripts read secrets is Yes, and a stack can set
  them to tokens it got its own way.

The `examples/` folder has five stacks built on these: Web Ideas (a card
for each section of [WEB_GUIDE.md](WEB_GUIDE.md)), ICNDB (a REST client
for one service), PostCard (a small Postman), Swatches (colors looked
up, converted and explained with The Color API, and a tour of
RandomCard's color features and sliders), and NASA (a card for each of
NASA's public services that answers, and a card where the user types
their key, saved with the stack only if they check Save key). Solitaire, beside them, plays
FreeCell, Klondike and Spider with playing cards as color icons, dragged
with `the mouse` and `the mouseLoc`.

### Modern controls

HyperCard had only buttons and fields; RandomCard adds the controls a
modern system has, as parts.

- **Sliders:** a button whose style is `slider`. Its contents is its
  value, kept within `the min` and `the max` (0 and 100 unless set) and on
  `the step` (1 unless set), as HTML's range input does. Dragging it sends
  `sliderMoved` each time the value changes, then `sliderChanged` when
  it's let go, if the value changed. A slider taller than it is wide runs
  up and down. Its name shows at the left in its `titleWidth`, as a
  popup's does; its `backColor` colors the filled part of the track.

```hypertalk
on mouseUp
  set the style of button "Red" to slider
  set the max of button "Red" to 255
  put 128 into button "Red"
end mouseUp

on sliderMoved
  put me into field "Red Value"
end sliderMoved

on sliderChanged
  answer "Red is now" && me & "."
end sliderChanged
```

- **Combo boxes:** a field's `choices` (one a line) put a ▼ in it; picking
  one fills the field, which can still be typed into.
- **Icons of any size, in color:** HyperCard's icons are 32×32 and black
  and white; RandomCard's can be any size and in color, and are drawn at
  their own size. Add one from a PNG, JPEG, GIF or BMP file with Add From
  File in Button Info; it's named for the file. `set the icon of me to
  "King of Hearts"` picks it by name, as for any icon. Pressed, a color
  icon darkens, where a black-and-white one reverses.

### Fields

- **Don't Save:** `set the dontSave of field "Results" to true`: the field
  works as usual, but opens empty.
- **Secure Text:** `set the secureText of field "Password" to true`: a
  password box. What's typed shows as dots (•), and can't be copied or
  cut; `find` passes it by. A script still gets its text (`put field
  "Password" into pw`). Its text is saved like any field's, so a field
  for a password usually has Don't Save too.
- **Colors:** `foreColor`, `backColor` and `borderColor` of buttons and
  fields, and `foreColor` of any chunk of a field.

### Images

An image is a part that shows a picture, beside buttons and fields: a field
for pictures. Its contents are where the picture comes from, so a script
fills it as it fills a field:

```hypertalk
put key "poster" of json movie into image "Poster"
set the fit of image "Poster" to fill
put the pictureWidth of image "Poster" into w
```

- **Sources:** an address on the web (http or https), a file (by its path,
  or beside the stack), or one of the stack's own pictures, by name or id.
  `the source of image` is the same as its contents.
- **Per card:** a background image shows a different picture on each card,
  as a background field holds different text, unless Shared Source is set.
- **From the web,** a picture loads in the background, so a script never
  waits for it, and once it's come it's kept for every image that shows it.
  The images on the card showing it are sent `imageLoaded source` when it
  comes, or `imageFailed source, why` when it can't.
- **`the fit`:** `fit` (all of it, as big as fits, centered; the default),
  `fill` (covers the image, its edges cut off), `stretch`, or `actual`
  (its own size, from the top left).
- **`the pictureWidth` and `the pictureHeight`:** the picture's own size;
  empty until it's loaded.
- **Styles:** `transparent`, `rectangle` (a frame) or `shadow`.
- **References:** `image "Poster"`, `image 2`, `card image id 40`, `the
  number of images`. A plain `image` means a background image, as `field`
  does. Alone, without a name or number, `image` is still a variable, as it
  was in HyperCard's stacks.
- **Making one:** the Image tool (Ctrl-drag on the card, as with buttons
  and fields), New Image in the Objects menu, and Image Info to set it up.
  A stack saves an image's source, not its picture.

The Tour's Pictures card has one.

### Parts

- **Layering:** `set the partNumber of button "Ace" to 200` moves a part
  in front of the others on its card or background; 1 is the back, and a
  number past the last is the front. Parts are drawn in this order, so a
  script can bring what it's dragging to the front.

### Painting and pictures

- `the penColor` and `the brushColor` paint in color: a name, `r,g,b`, or
  hex as on the web (`#FF8000` or `#F80`).
- `the spraySize` (the circle it sprays in, 2 to 64 pixels across; 16 in
  HyperCard) and `the sprayDensity` (dots at a time, 1 to 200; 12 in
  HyperCard).
- `import paint from file` reads PNG, JPEG, GIF, BMP, MacPaint and PICT;
  `export paint to file` writes PNG.

### Sound

- **Songs:** soundtracker modules (MOD, XM, S3M, IT) a stack carries play
  with `play "name"`, looping beside sound effects, until `play stop
  "name"`.
- `the soundVolume`, from 0 to 7.

### Text and the keyboard

- **Unicode:** text is Unicode throughout. `charToNum("花")` is 33457 and
  `numToChar(26413)` is 札.
- `textWidth(text [, font, size, style])` and `the textWidth of` a chunk:
  its width in pixels by HyperCard's own font measurements.
- `the keysDown`: the keys held now, by name (`a`, `shift`, `left`,
  `space`…), separated by commas.
- `flush keys`: drops keys typed but not yet handled.

### The system

`the osName` (`macos`, `linux` or `windows`), `the osVersion`, `the
pathSeparator`: for scripts that work with files on any system. `the
version` is 2.41, the version of HyperCard RandomCard follows.

## Differences from HyperCard

RandomCard keeps HyperCard's features and language, not the old Mac they
ran on:

- **Text is Unicode.** `charToNum` and `numToChar` use Unicode code points,
  not Mac Roman codes. Old stacks are converted when imported: Mac Roman
  text, and Japanese (MacJapanese) for stacks made with HyperCard J.
- **Paths are the system's:** `/Users/bill/Notes.txt`, not `Macintosh
  HD:Notes.txt`. Stacks that build Mac paths are updated by fix steps in
  our copies ([FIX_STEPS.tsv](FIX_STEPS.tsv)).
- **Compiled externals don't run.** The common ones are built in (see
  above); stacks that need others say "Can't understand".
- **AppleEvents, AppleScript and other programs** aren't there yet, and
  scripts that ask are told so: `there is a scriptingLanguage AppleScript`
  is false, `the version of scriptingLanguage "AppleScript"` is 0,
  `request … of program` and `send … to program` leave an error in the
  result, `answer program` comes back canceled, and `do … as AppleScript`
  says there's no such language. See COMPLIANCE.md.
- **What's still missing** from HyperCard 2.4.1 (report printing, some
  window properties and a few messages) is
  listed in COMPLIANCE.md and on the roadmap.
