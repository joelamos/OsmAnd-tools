# views <folder with map.obf> <name, such as utah-patch>
views() {
	both="showCycleRoutes=true hikingRoutesOSMC=walkingRoutesOSMC"
	case $2 in
	new-hampshire*)
		draw "$1" "$2-both" 43.250:-71.690 12 1200 600 $both
		draw "$1" "$2-cycling" 43.250:-71.690 12 1200 600 showCycleRoutes=true
		draw "$1" "$2-hiking" 43.250:-71.690 12 1200 600 hikingRoutesOSMC=walkingRoutesOSMC
		draw "$1" "$2-detail" 43.2545:-71.6000 14 1200 600 $both ;;
	utah*)
		draw "$1" "$2-both" 40.790:-111.850 12 1200 1000 $both
		draw "$1" "$2-cycling" 40.790:-111.850 12 1200 1000 showCycleRoutes=true
		draw "$1" "$2-hiking" 40.790:-111.850 12 1200 1000 hikingRoutesOSMC=walkingRoutesOSMC
		draw "$1" "$2-detail" 40.800:-111.875 14 1200 1000 $both ;;
	esac
}
