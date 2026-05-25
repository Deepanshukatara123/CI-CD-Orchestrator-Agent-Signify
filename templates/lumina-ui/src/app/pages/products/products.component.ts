import { Component, inject, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ProductService } from '../../services/product.service';
import { Product } from '../../shared/models/product.model';

@Component({
  selector: 'app-products',
  standalone: true,
  imports: [CommonModule],
  template: `
    <h2>Products</h2>
    <div class="grid">
      @for (product of products; track product.id) {
        <div class="card">
          <h3>{{ product.name }}</h3>
          <p>{{ product.description }}</p>
          <span class="price">\${{ product.price }}</span>
        </div>
      }
    </div>
  `,
  styles: [`.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 1.5rem; }
    .card { border: 1px solid #ddd; border-radius: 8px; padding: 1.5rem; }
    .price { font-weight: bold; color: #e94560; }`],
})
export class ProductsComponent implements OnInit {
  private productService = inject(ProductService);
  products: Product[] = [];
  ngOnInit() { this.productService.getProducts().subscribe(d => this.products = d); }
}
