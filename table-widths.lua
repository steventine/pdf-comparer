-- Set equal relative widths on all tables so pandoc emits wrapping p{} columns
-- Compatible with pandoc 2.9 table structure
function Table(tbl)
  local n = #tbl.aligns
  local w = 1 / n
  local widths = {}
  for i = 1, n do
    widths[i] = w
  end
  tbl.widths = widths
  return tbl
end
