# The two-register Copy search with the left-bit copy table

Source: email message `1a2885739f50ca63`, 18 December 2026, `wvns-eleven-20261218.zip`,
item 4. Committed unchanged.

`search_two_write_copy.c` one directory up tests Copy's (v,v) rule on the two pure inputs only.
These two programs test the left-bit criterion the chapter names:

- `item04_search_two_write_copy_copytable.c` is the committed criteria with the 01-to-00 copy
  table added; on the any-wall exit it prints 8050, as the chapter's account of its first version says.
- `item04_search_farside_copytable.c` fixes both criteria: right-edge exit and the left bit for
  both mixed inputs, (0,1) and (1,0). `results/item04_farside.txt` is its run at 5,000,000 walks:
  every count zero.

    gcc -O2 -o item04_search_farside item04_search_farside_copytable.c && ./item04_search_farside 60 5000000
