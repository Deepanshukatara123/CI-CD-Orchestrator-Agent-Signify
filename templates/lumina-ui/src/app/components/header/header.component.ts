import { Component } from '@angular/core';

@Component({
  selector: 'app-header',
  standalone: true,
  template: `<nav><a href="/">Home</a> <a href="/products">Products</a> <a href="/cart">Cart</a></nav>`,
  styles: [`nav { display: flex; gap: 1rem; } a { color: #fff; text-decoration: none; }`],
})
export class HeaderComponent {}
