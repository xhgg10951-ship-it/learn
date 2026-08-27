import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.List;

public class SortingDemo {
    static final class Product implements Comparable<Product> {
        private final String name;
        private final double price;

        Product(String name, double price) {
            this.name = name;
            this.price = price;
        }

        @Override
        public int compareTo(Product other) {
            return Double.compare(this.price, other.price);
        }

        @Override
        public String toString() {
            return name + "(" + price + ")";
        }
    }

    public static void main(String[] args) {
        List<Product> products = new ArrayList<>(Arrays.asList(
            new Product("Coffee", 30.0),
            new Product("Book", 20.0),
            new Product("Cable", 20.0),
            new Product("Pen", 10.0)
        ));

        products.sort(null);
        System.out.println("Natural: " + products);

        products.sort(Comparator.comparing(product -> product.name));
        System.out.println("By name: " + products);

        Comparator<Product> byPriceDesc =
            Comparator.comparingDouble((Product product) -> product.price)
                      .reversed();
        products.sort(byPriceDesc);
        System.out.println("Price desc: " + products);

        Comparator<Product> byPriceDescThenName =
            byPriceDesc.thenComparing(product -> product.name);
        products.sort(byPriceDescThenName);
        System.out.println("Price desc, then name: " + products);
    }
}
