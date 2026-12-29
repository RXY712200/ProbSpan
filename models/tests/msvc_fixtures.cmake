# MSVC rejects static UCRT NAN/INFINITY initializers under /fp:strict.
# Limit the default precise mode to the three legacy fixture readers.
if(MSVC)
  set_source_files_properties(tests/oracle_parity.c tests/analysis_parity.c
    tests/state_parity.c PROPERTIES COMPILE_OPTIONS "/fp:precise")
endif()
