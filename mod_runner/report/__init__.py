# Report tools shared by the PSLF and PSS(R)E apps (the MOD tab): check / refresh an EXISTING Word report.
#   tables.py        model parameter tables vs the model file (each app passes its DYD / DYR reader and catalogue)
#   steady_state.py  Tables 4-1..4-3 vs the SAV (each app passes its SAV reader)
#   plots.py         each saved run's plot.png into the matching Results figure
# Simulator-free: each app's 07_REPORT_TABLES scripts are thin wrappers that pass in what needs PSLF / psspy.
