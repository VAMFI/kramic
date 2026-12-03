# Task: Build Unit-Safe Temperature & Weight Converter CLI

Create `convert.py` supporting:
- `python3 convert.py --temp 68 --from F --to C` -> prints `20.00`
- `python3 convert.py --temp 0 --from C --to F` -> prints `32.00`
- `python3 convert.py --weight 10 --from kg --to lb` -> prints `22.05` (`1 kg = 2.20462 lb`)

Add `test_convert.py` using `unittest` and ensure all tests pass.
