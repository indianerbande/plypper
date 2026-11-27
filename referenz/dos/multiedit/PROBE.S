macro PROBE {
    str active_name;
    int active_line;
    int active_column;

    Shell_to_Dos('ECHO BEGIN ' + File_Name + ' > D:\HERITEST\OBSERVE.TXT', TRUE);
    RM('LANGUAGE^COMPILE');
    active_name = File_Name;
    active_line = C_Line;
    active_column = C_Col;
    Shell_to_Dos('ECHO AFTER ' + active_name + ':' + Str(active_line) + ':' + Str(active_column) + ' >> D:\HERITEST\OBSERVE.TXT', TRUE);
    RM('LANGUAGE^CMPERROR');
    active_name = File_Name;
    active_line = C_Line;
    active_column = C_Col;
    Shell_to_Dos('ECHO NEXT ' + active_name + ':' + Str(active_line) + ':' + Str(active_column) + ' >> D:\HERITEST\OBSERVE.TXT', TRUE);
    RM('EXIT^EXIT /NP=1');
}
