#define FACTOR 3
#define Mixed 9
#define TWICE(n) ((n) * 2)
#xtranslate TIMESFACTOR(<n>) => ((<n>) * FACTOR)
#command RECORD <name> NUMBER <value> => APPEND BLANK; REPLACE CODE WITH <name>, PAYLOAD WITH <value>
