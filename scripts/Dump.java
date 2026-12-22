import java.util.*;

/** Prints every object of an OBF file as ObfCompare sees it: Dump file.obf [text to look for] */
public class Dump {
	public static void main(String[] a) throws Exception {
		long[] n = new long[3];
		ObfCompare.scan(a[0], n, s -> { if (a.length < 2 || s.contains(a[1])) System.out.println(s.length() > 1500 ? s.substring(0, 1500) : s); });
	}
}
