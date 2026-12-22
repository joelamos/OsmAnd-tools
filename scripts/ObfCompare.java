import java.io.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.function.Consumer;
import java.util.zip.GZIPOutputStream;

import gnu.trove.map.hash.TLongIntHashMap;
import net.osmand.ResultMatcher;
import net.osmand.binary.*;
import net.osmand.binary.BinaryMapIndexReader.*;
import net.osmand.binary.BinaryMapRouteReaderAdapter.*;
import net.osmand.data.Amenity;

/**
 * Decodes every map object, POI and routing object of two OBF files and lists the ones that differ.
 * Tags are sorted, because their stored order depends on how often each tag occurs in the file.
 * Address and transport sections are compared as raw bytes. Fails if they differ, and with -separate if anything differs.
 *
 * ObfCompare [-separate [-transport-split]] a.obf b.obf differences.gz
 * -separate: b was built from an extract in which relations with lists were split (split_relations.py).
 *            Ids of the split relations and ids generated for route objects are left out of the comparison, but
 *            the list of differences has the route_id.
 * -transport-split: relations of buses or trains were split too, so the transport section may differ.
 */
public class ObfCompare {
	static boolean separate;
	static String routeId; // of the object that is being compared

	public static void main(String[] args) throws Exception {
		List<String> a = new ArrayList<>(Arrays.asList(args));
		separate = a.remove("-separate");
		boolean transportSplit = a.remove("-transport-split");
		TLongIntHashMap first = new TLongIntHashMap(), second = new TLongIntHashMap();
		long[] c1 = new long[3], c2 = new long[3];
		scan(a.get(0), c1, s -> count(first, s));
		scan(a.get(1), c2, s -> count(second, s));
		String[] kinds = {"map", "poi", "road"};
		for (int i = 0; i < 3; i++) {
			System.out.printf("%s objects: %d, %d%n", kinds[i], c1[i], c2[i]);
		}
		Map<String, Integer> stat = new TreeMap<>();
		try (PrintWriter out = new PrintWriter(new OutputStreamWriter(new GZIPOutputStream(new FileOutputStream(a.get(2))), StandardCharsets.UTF_8))) {
			scan(a.get(0), new long[3], s -> only("-", s, second, out, stat));
			scan(a.get(1), new long[3], s -> only("+", s, first, out, stat));
		}
		System.out.println("only in first (-) or second (+): " + stat);
		boolean equal = true;
		for (String part : new String[]{"address", "transport"}) {
			boolean same = bytes(a.get(0), part).equals(bytes(a.get(1), part));
			System.out.println(part + " bytes equal: " + same + " " + bytes(a.get(0), part));
			equal &= same || transportSplit && part.equals("transport");
		}
		if (separate && !stat.isEmpty() || !equal) {
			System.exit(1);
		}
	}

	static void count(TLongIntHashMap m, String s) {
		m.adjustOrPutValue(hash(s), 1, 1);
	}

	static void only(String sign, String s, TLongIntHashMap other, PrintWriter out, Map<String, Integer> stat) {
		long h = hash(s);
		if (other.get(h) > 0) {
			other.adjustValue(h, -1);
			return;
		}
		out.println(sign + s + (separate && routeId != null ? "\t" + routeId : ""));
		stat.merge(sign + s.substring(0, s.indexOf('\t')), 1, Integer::sum);
	}

	static long hash(String s) {
		long h1 = 1125899906842597L;
		for (int i = 0; i < s.length(); i++) {
			h1 = 1099511628211L * (h1 ^ s.charAt(i)) + (h1 >>> 29);
		}
		return h1;
	}

	static void scan(String file, long[] counts, Consumer<String> sink) throws Exception {
		File f = new File(file);
		BinaryMapIndexReader r = new BinaryMapIndexReader(new RandomAccessFile(f, "r"), f);
		int max = Integer.MAX_VALUE;
		for (MapIndex mi : r.getMapIndexes()) {
			for (MapRoot root : mi.getRoots()) {
				r.searchMapIndex(BinaryMapIndexReader.buildSearchRequest(0, max, 0, max, root.getMaxZoom(), null, matcher(o -> {
					counts[0]++;
					sink.accept(map(o, root.getMinZoom() + "-" + root.getMaxZoom()));
				})), mi);
			}
		}
		r.searchPoi(BinaryMapIndexReader.buildSearchPoiRequest(0, max, 0, max, -1, BinaryMapIndexReader.ACCEPT_ALL_POI_TYPE_FILTER, matcher(o -> {
			counts[1]++;
			sink.accept(poi(o));
		})));
		for (RouteRegion reg : r.getRoutingIndexes()) {
			for (int base = 0; base < 2; base++) {
				List<RouteSubregion> subs = base == 1 ? reg.getBaseSubregions() : reg.getSubregions();
				String kind = base == 1 ? "base" : "full";
				List<RouteSubregion> found = r.searchRouteIndexTree(BinaryMapIndexReader.buildSearchRequest(0, max, 0, max, base == 1 ? 10 : 15, null), subs);
				r.loadRouteIndexData(found, matcher(o -> {
					counts[2]++;
					sink.accept(road(o, kind));
				}));
			}
		}
		r.close();
	}

	interface Visit<T> { void accept(T t); }

	static <T> ResultMatcher<T> matcher(Visit<T> v) {
		return new ResultMatcher<T>() {
			public boolean publish(T t) { v.accept(t); return false; }
			public boolean isCancelled() { return false; }
		};
	}

	static boolean relationId(String tag) {
		return tag.endsWith("relation_id") || tag.equals("route_id") || tag.equals("route_members_ids");
	}

	static String line(String kind, long id, Collection<String> tags, String geometry) {
		routeId = tags.stream().filter(t -> t.startsWith("route_id=")).findFirst().orElse(null);
		boolean generated = separate && routeId != null;
		List<String> sorted = new ArrayList<>(tags);
		if (separate) {
			sorted.removeIf(t -> relationId(t.substring(0, t.indexOf('='))));
		}
		Collections.sort(sorted);
		return kind + "\t" + (generated ? "route" : String.valueOf(id)) + "\t" + String.join("|", sorted).replace('\n', ' ').replace('\t', ' ') + "\t" + geometry;
	}

	static String map(BinaryMapDataObject o, String zooms) {
		List<String> tags = new ArrayList<>();
		for (int t : o.getTypes()) {
			TagValuePair p = o.getMapIndex().decodeType(t);
			tags.add("main:" + p.tag + "=" + (p.value == null ? "" : p.value));
		}
		if (o.getAdditionalTypes() != null) {
			for (int t : o.getAdditionalTypes()) {
				TagValuePair p = o.getMapIndex().decodeType(t);
				tags.add(p.tag + "=" + (p.value == null ? "" : p.value));
			}
		}
		if (o.getObjectNames() != null) {
			o.getObjectNames().forEachEntry((k, v) -> {
				tags.add(o.getMapIndex().decodeType(k).tag + "=" + v);
				return true;
			});
		}
		StringBuilder g = new StringBuilder(zooms).append(o.isArea() ? " area" : "");
		for (int i = 0; i < o.getPointsLength(); i++) {
			g.append(' ').append(o.getPoint31XTile(i)).append(',').append(o.getPoint31YTile(i));
		}
		if (o.getPolygonInnerCoordinates() != null) {
			g.append(Arrays.deepToString(o.getPolygonInnerCoordinates()));
		}
		if (o.isLabelSpecified()) {
			g.append(" label ").append(o.getLabelX()).append(',').append(o.getLabelY());
		}
		return line("map", o.getId(), tags, g.toString());
	}

	static String poi(Amenity a) {
		List<String> tags = new ArrayList<>();
		tags.add("type=" + a.getType().getKeyName() + "/" + a.getSubType());
		tags.add("name=" + a.getName());
		a.getNamesMap(true).forEach((k, v) -> tags.add("name:" + k + "=" + v));
		for (String k : a.getAdditionalInfoKeys()) {
			tags.add(k + "=" + a.getAdditionalInfo(k));
		}
		return line("poi", a.getId(), tags, a.getLocation().getLatitude() + "," + a.getLocation().getLongitude());
	}

	static String road(RouteDataObject o, String kind) {
		List<String> tags = new ArrayList<>();
		for (int t : o.getTypes()) {
			RouteTypeRule r = o.region.quickGetEncodingRule(t);
			tags.add(r.getTag() + "=" + r.getValue());
		}
		if (o.getNameIds() != null) {
			for (int k : o.getNameIds()) {
				tags.add(o.region.quickGetEncodingRule(k).getTag() + "=" + o.getNames().get(k));
			}
		}
		StringBuilder g = new StringBuilder(kind);
		for (int i = 0; i < o.getPointsLength(); i++) {
			g.append(' ').append(o.getPoint31XTile(i)).append(',').append(o.getPoint31YTile(i));
			List<String> pt = new ArrayList<>();
			if (o.getPointTypes(i) != null) {
				for (int t : o.getPointTypes(i)) {
					RouteTypeRule r = o.region.quickGetEncodingRule(t);
					pt.add(r.getTag() + "=" + r.getValue());
				}
			}
			if (o.getPointNames(i) != null) {
				for (int k = 0; k < o.getPointNames(i).length; k++) {
					pt.add(o.region.quickGetEncodingRule(o.getPointNameTypes(i)[k]).getTag() + "=" + o.getPointNames(i)[k]);
				}
			}
			Collections.sort(pt);
			g.append(pt.isEmpty() ? "" : pt);
		}
		for (int i = 0; i < o.getRestrictionLength(); i++) {
			g.append(" r").append(o.getRestrictionType(i)).append(':').append(o.getRestrictionId(i)).append(':').append(o.getRestrictionVia(i));
		}
		return line("road", o.getId(), tags, g.toString().replace('\n', ' '));
	}

	static String bytes(String file, String kind) throws Exception {
		File f = new File(file);
		BinaryMapIndexReader r = new BinaryMapIndexReader(new RandomAccessFile(f, "r"), f);
		StringBuilder res = new StringBuilder();
		for (BinaryIndexPart p : r.getIndexes()) {
			String n = p.getClass().getSimpleName();
			if (n.toLowerCase().startsWith(kind)) {
				MessageDigest md = MessageDigest.getInstance("SHA-256");
				try (RandomAccessFile raf = new RandomAccessFile(f, "r")) {
					raf.seek(p.getFilePointer());
					byte[] b = new byte[1 << 16];
					long left = p.getLength();
					while (left > 0) {
						int k = raf.read(b, 0, (int) Math.min(b.length, left));
						if (k < 0) break;
						md.update(b, 0, k);
						left -= k;
					}
				}
				res.append(n).append(' ').append(p.getLength()).append(' ').append(HexFormat.of().formatHex(md.digest(), 0, 8)).append(' ');
			}
		}
		r.close();
		return res.toString().trim();
	}
}
