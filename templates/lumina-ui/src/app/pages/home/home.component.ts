import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';

@Component({
  selector: 'app-home',
  standalone: true,
  imports: [RouterLink],
  template: `
    <section class="hero">
      <h2>Welcome to LuminaShop</h2>
      <p>Discover our curated collection of premium products.</p>
      <a routerLink="/products" class="btn-primary">Browse Products</a>
    </section>
  `,
  styles: [`.hero { text-align: center; padding: 4rem 2rem; }
    .btn-primary { display: inline-block; margin-top: 1rem; padding: 0.75rem 2rem;
      background: #e94560; color: #fff; text-decoration: none; border-radius: 4px; }`],
})
export class HomeComponent {}
