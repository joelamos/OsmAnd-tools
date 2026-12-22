import java.util.*;

import net.osmand.shared.binary.*;
import net.osmand.shared.data.Amenity;
import net.osmand.shared.data.KLatLon;
import net.osmand.shared.gpx.GpxFile;
import net.osmand.shared.gpx.primitives.*;
import net.osmand.shared.osm.MapPoiTypes;
import net.osmand.shared.travel.*;
import net.osmand.shared.util.KMapUtils;

/**
 * Opens routes the way the app does when one is tapped or found by search: the POI gives the route its type and tags, and
 * TravelObfGpxBuilder reads the track from the map section and builds the GPX file. TravelObfHelper lists the routes under a
 * tap on the map; the last column has those with the same name as the route.
 *
 * OpenRoutes file.obf O10657432 [O...]
 */
public class OpenRoutes {
	public static void main(String[] args) throws Exception {
		net.osmand.shared.util.PlatformUtil.INSTANCE.initialize(new net.osmand.obf.ToolsOsmAndContextImpl());
		MapPoiTypes types = new MapPoiTypes(null);
		types.initFromString(new String(net.osmand.osm.MapPoiTypes.class.getResourceAsStream("poi_types.xml").readAllBytes(), "UTF-8"));
		MapPoiTypes.Companion.setDefault(types);
		BinaryMapIndexReader reader = new BinaryMapIndexReader(args[0]);
		AmenityIndexRepository repo = new BinaryAmenityIndexRepository(args[0], () -> reader);
		TravelObfContext context = new TravelObfContext() {
			public List<AmenityIndexRepository> getWikivoyageRepositories() { return List.of(); }
			public List<AmenityIndexRepository> getTravelGpxRepositories() { return List.of(repo); }
			public String getLanguage() { return "en"; }
			public KLatLon getMapLocation() { return null; }
			public String getAppVersion() { return "test"; }
		};
		TravelObfHelper helper = new TravelObfHelper(context, TravelBookmarks.Companion.getNONE());
		Set<String> allTypes = Set.of("hiking", "bicycle", "mtb", "horse", "running", "ski", "canoe", "fitness_trail", "inline_skates");
		for (String routeId : Arrays.asList(args).subList(1, args.length)) {
			Map<String, Amenity> byType = new TreeMap<>();
			ResultMatcher<Amenity> matcher = new ResultMatcher<>() {
				public boolean publish(Amenity a) {
					if (a.isRouteTrack() && osmId(a.getRouteId()) == osmId(routeId)) {
						byType.putIfAbsent(a.getSubType() + " " + new TravelGpx(a).activityType + "\t" + a.getRouteId(), a);
					}
					return false;
				}
				public boolean isCancelled() { return false; }
			};
			int max = Integer.MAX_VALUE;
			// the modes of relation 123 are O123, O0123, O00123... until one isn't found
			int found = -1;
			for (String id = routeId; found < byType.size(); id = "O0" + id.substring(1)) {
				found = byType.size();
				repo.searchPoiByName(SearchRequest.Companion.buildSearchPoiRequest(0, 0, id, 0, max, 0, max,
						TravelObfGpxBuilder.Companion.getSearchFilter("route_track"), matcher, null));
			}
			for (Map.Entry<String, Amenity> e : byType.entrySet()) {
				TravelGpx route = new TravelGpx(e.getValue());
				GpxFile gpx = new TravelObfGpxBuilder(context).buildGpxFile(List.of(repo), route, () -> false);
				double meters = 0;
				int segments = 0, points = 0;
				for (Track t : gpx.getTracks()) {
					for (TrkSegment s : t.getSegments()) {
						segments++;
						points += s.getPoints().size();
						for (int i = 1; i < s.getPoints().size(); i++) {
							WptPt a = s.getPoints().get(i - 1), b = s.getPoints().get(i);
							meters += KMapUtils.INSTANCE.getDistance(a.getLat(), a.getLon(), b.getLat(), b.getLon());
						}
					}
				}
				List<String> tapped = new ArrayList<>();
				for (TravelGpx t : helper.searchTravelGpxByRouteTypes(e.getValue().getLocation(), allTypes, null)) {
					if (Objects.equals(t.getTitle(), route.getTitle())) {
						tapped.add(String.valueOf(t.activityType));
					}
				}
				Collections.sort(tapped);
				System.out.printf("%s | %s | %s | %s | %.1f km, %d segments, %d points | tap: %s%n", e.getValue().getRouteId(), route.getTitle(), e.getKey().split("\t")[0],
						network(e.getValue()), meters / 1000, segments, points, String.join(", ", tapped));
			}
			if (byType.isEmpty()) {
				System.out.println(routeId + " | not found");
			}
		}
	}

	static long osmId(String routeId) {
		return ObfConstants.INSTANCE.getOsmIdFromPrefixedRouteId(routeId);
	}

	static String network(Amenity a) {
		List<String> res = new ArrayList<>();
		for (String key : a.getAdditionalInfoKeys()) {
			if (key.startsWith("network")) {
				res.add(key.contains("_") ? key.substring(8) : a.getAdditionalInfo(key));
			}
		}
		return res.isEmpty() ? "no network" : String.join(", ", res);
	}
}
