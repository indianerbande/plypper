#ifndef PLYPPER_OOP_CH
#define PLYPPER_OOP_CH

#translate INITIALIZE SYSTEM => MakeSystem()
#translate RESET SYSTEM => oSystem:UnsetSystem()

#translate DEFINE DESKTOP <desk> [HEADER <heading>] [FOOTER <foot>] [BACKGROUND <fill>] => <desk> := Desktop():NewDesktop(<heading>, <foot>, <fill>)
#translate SHOW DESKTOP <desk> => <desk>:Show()
#translate HIDE DESKTOP <desk> => <desk>:Hide()

#translate DEFINE POPUP <menu> ON <row>, <col> [ACTIVATE <active>] [<boxed:BOX>] [<double:DOUBLE>] => <menu> := PromptMenu():NewMenu(<row>, <col>, .F., <active>, <.boxed.>, <.double.>)
#translate DEFINE PROMPT <(caption)> FOR <menu> => <menu>:AddPrompt(<caption>)
#translate POPUP <menu> TO <selection> => <menu>:MenuEvent() ; <selection> := <menu>:Active
#translate HIDE POPUP <menu> => <menu>:Hide()

#translate DEFINE MESSAGE <dialog> [HEADER <heading>] [MESSAGE <body>] [TIMEOUT <seconds>] [<restore:AUTORESTORE>] => <dialog> := Message():NewMessage(<body>, <heading>, <seconds>, , <.restore.>)
#translate SHOW MESSAGE <dialog> => <dialog>:Show()
#translate HIDE MESSAGE <dialog> => <dialog>:Hide()
#endif
