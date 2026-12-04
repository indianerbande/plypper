#ifndef PLYPPER_RCOOP_CH
#define PLYPPER_RCOOP_CH
#command VARIABLE <key> IN <section> IS <value> [DESCRIBE <description>] [PICTURE <picture>] [RANGE <low>,<high>] [DEFAULT <initial>] [WHEN <before>] [VALID <after>] [<hidden:HIDDEN>] [GERMAN <de>] [ENGLISH <en>] [FRENCH <fr>] [LANGUAGE <language>] => Add2SysDB(<"key">,<value>,<description>,<"section">,<picture>,<low>,<high>,<initial>,<before>,<after>,<de>,<en>,<fr>,<"language">,<.hidden.>)
#command NEW BARMENU <bar> [LINE <row>] [MESSAGE ON <msgrow>] => <bar> := Bar():New(<row>,<msgrow>)
#command NEW POPUP <popup> [TOP <row>] [LEFT <col>] [MESSAGE ON <msgrow>] => <popup> := PopupMenu():New(<row>,<col>,<msgrow>)
#command NEW PROMPT <item> INTO <menu> [TOP <row>] [LEFT <col>] CAPTION <label> [COLOR <colors>] [CONTENT <action>] [ID <id>] [MESSAGE <msg>] => <item> := Prompt():New(<row>,<col>,<label>,<colors>,<action>,<id>,<msg>) ; <menu>:AddItem(<item>)
#command PUBLISH <name> AS <value> => IF Type(<"name">) == "U" ; PUBLIC <name> := <value> ; ENDIF
#translate NTRIM(<num>) => AllTrim(Str(<num>))
#translate FILLRIGHT(<text>,<size>) => Right(Space(<size>)+<text>,<size>)
#translate FILLLEFT(<text>,<size>) => Left(<text>+Space(<size>),<size>)
#translate DELLEFT(<text>,<size>) => Left(<text>,Len(<text>)-<size>)
#translate DELRIGHT(<text>,<size>) => Right(<text>,Len(<text>)-<size>)
#translate DEFAULT <name> = <value> => <name> := IIf(<name> == NIL,<value>,<name>)
#translate DEFAULT <name> := <value> => <name> := IIf(<name> == NIL,<value>,<name>)
#translate COFF => SET CURSOR OFF
#translate CON => SET CURSOR ON
#endif
