if (.revision | type == "string") and (.notice | type == "string") then
  { revision, notice }
else
  error("invalid fixture")
end
