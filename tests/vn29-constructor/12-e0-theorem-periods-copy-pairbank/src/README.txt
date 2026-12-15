vn29-20261215-1806-next.zip
Four items from chapters 14, 15 and 23, and what was run here.

What is inside

  README.txt                       this file
  01_pulser_reverse_path.txt       item 1: is the reverse path tested? Result: tested, and it is a theorem
  02_counter_divisibility.txt      item 2: does the counter need a period that is a multiple of five? Result: no
  03_copy_fanout.txt               item 3: a Copy that writes two registers. Bounded negative, space stated
  04_pair_bank_second_cause.txt    item 4: the bank's second cause. Isolated already; the confirming run is his
  e0_check.py                      item 1's script
  counter_periods.py               item 2's script
  copy_two_registers.py            item 3's script
  results/                         the output of each, as run here on 15 December

Which are closed and which are his

  Item 1  closed here. The reverse path is tested: special to ordinary cannot be generated at
          all. Verified exhaustively here over 5,153,632 (self state, neighbourhood) pairs.
  Item 2  closed here. The counter reads 0,1,2,3,0,1 at periods 141 to 157, four of them
          multiples of five and five not. The condition that bites is P - L_ret, not divisibility.
  Item 3  bounded negative here over two named placements and 35 placements on a stated grid.
          The search over new bodies is his; the txt gives the shape and the assertion.
  Item 4  the cause is isolated in the pair-read package's own report: corridor length 159
          against 136, so the second ant arrives 23 ticks late. The confirming run with
          equal-length corridors is his; the txt gives the commands.

How to run what is here

  e0_check.py        --pkg DIR   about 10 s   DIR holds vn29.py
  counter_periods.py --pkg DIR   about 30 s   DIR holds chain4_measure.py, chain3.py, pp1.py, vn29.py
  copy_two_registers.py --pkg DIR  about 6 s  DIR holds antlib.py

Each writes its table to stdout; results/ has the copy produced here.
