import { Component, Input } from '@angular/core';

@Component({
  selector: 'app-severity-chip',
  standalone: true,
  template: `<span class="chip" [class]="severity">{{ severity }}</span>`,
  styles: [
    `
      .chip {
        display: inline-flex;
        align-items: center;
        padding: 4px 10px;
        border-radius: 2px;
        font-size: 0.78rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        border: 1px solid transparent;
      }
      .critical { background: #f4e3db; color: var(--secondary-dark); border-color: #f39268; }
      .high { background: #faf3d1; color: var(--warning); border-color: #ffbe2e; }
      .medium { background: #d9e8f6; color: var(--info); border-color: #73b3e7; }
      .low, .info { background: #ecf3ec; color: var(--success); border-color: #70e17b; }
    `,
  ],
})
export class SeverityChipComponent {
  @Input({ required: true }) severity = 'info';
}
