# Synchronous FIFO spec
- 8-bit data, 16 entries, single clock, active-low async reset
- Write when wr_en=1 and full=0; ignored when full
- Read when rd_en=1 and empty=0; ignored when empty
- dout updates one clock after a read
- Same-cycle read and write allowed; flags use pre-edge state
- full=1 when 16 entries stored, empty=1 when 0 entries stored
