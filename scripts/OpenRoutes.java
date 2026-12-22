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
 * TravelObfGpxBuilder reads the track from the map section and builds the GPX file.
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
		for (String routeId : Arrays.asList(args).subList(1, args.length)) {
			Map<String, Amenity> byType = new TreeMap<>();
			ResultMatcher<Amenity> matcher = new ResultMatcher<>() {
				public boolean publish(Amenity a) {
					if (routeId.equals(a.getRouteId()) && a.isRouteTrack()) {
						byType.putIfAbsent(a.getSubType() + " " + new TravelGpx(a).activityType, a);
					}
					return false;
				}
				public boolean isCancelled() { return false; }
			};
			int max = Integer.MAX_VALUE;
			repo.searchPoiByName(SearchRequest.Companion.buildSearchPoiRequest(0, 0, routeId, 0, max, 0, max,
					TravelObfGpxBuilder.Companion.getSearchFilter("route_track"), matcher, null));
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
				System.out.printf("%s | %s | %s | %s | %.1f km, %d segments, %d points%n", routeId, route.getTitle(), e.getKey(),
						network(e.getValue()), meters / 1000, segments, points);
			}
			if (byType.isEmpty()) {
				System.out.println(routeId + " | not found");
			}
		}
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
