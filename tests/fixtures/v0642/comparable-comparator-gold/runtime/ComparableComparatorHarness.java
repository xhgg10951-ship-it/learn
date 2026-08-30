import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;

// Acceptance-only runtime harness. It is not a learner-facing durable prototype.
public class ComparableComparatorHarness {
    record Product(String name, int price) implements Comparable<Product> {
        @Override
        public int compareTo(Product other) {
            return Integer.compare(price, other.price);
        }

        @Override
        public String toString() {
            return name + "(" + price + ")";
        }
    }

    static List<Product> products() {
        return new ArrayList<>(List.of(
            new Product("Coffee", 30),
            new Product("Cable", 20),
            new Product("Book", 20),
            new Product("Pen", 10)
        ));
    }

    public static void main(String[] args) {
        List<Product> byDefault = products();
        Collections.sort(byDefault);
        System.out.println("Default price: " + byDefault);

        List<Product> byName = products();
        byName.sort(Comparator.comparing(Product::name));
        System.out.println("Page by name: " + byName);

        List<Product> byPriceDesc = products();
        byPriceDesc.sort(Comparator.comparingInt(Product::price).reversed());
        System.out.println("Price desc: " + byPriceDesc);

        List<Product> byPriceDescThenName = products();
        byPriceDescThenName.sort(
            Comparator.comparingInt(Product::price)
                      .reversed()
                      .thenComparing(Product::name)
        );
        System.out.println("Price desc then name: " + byPriceDescThenName);
    }
}
