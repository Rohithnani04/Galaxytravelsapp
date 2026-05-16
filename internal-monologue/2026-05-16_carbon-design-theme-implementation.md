# IBM Carbon Design Theme Implementation

**Date:** 2026-05-16  
**Task:** Convert Galaxium Travels UI from custom space theme to IBM Carbon Design System

## Summary
Started implementation of IBM Carbon Design System to replace the custom space-themed UI. This is a significant UI overhaul that requires careful component refactoring.

## Progress Completed

### 1. Package Installation ✅
- Installed `@carbon/react@1.107.1`
- Installed `@carbon/styles@1.106.0`
- Installed `@carbon/icons-react@11.80.0`

### 2. Global Styles Updated ✅
**File:** `booking_system_frontend/src/index.css`
- Imported Carbon CSS: `@carbon/styles/css/styles.css` and `@carbon/styles/css/themes.css`
- Updated body styles to use Carbon design tokens (--cds-background, --cds-text-primary)
- Changed font family to IBM Plex Sans
- Created Carbon-themed utility classes:
  - `.carbon-card` - Card component with Carbon layer styling
  - `.carbon-btn-primary` - Primary button with Carbon blue
  - `.carbon-btn-secondary` - Secondary button styling
  - `.carbon-input` - Input field with Carbon field styling
- Updated scrollbar to use Carbon colors

### 3. Tailwind Config Updated ✅
**File:** `booking_system_frontend/tailwind.config.js`
- Replaced space theme colors with Carbon Design System colors:
  - Background: `#161616` (carbon-bg)
  - Layers: `#262626`, `#393939`, `#525252`
  - Text: `#f4f4f4` (primary), `#c6c6c6` (secondary)
  - Interactive: `#0f62fe` (Carbon blue)
  - Support colors: error, success, warning, info
- Added IBM Plex Sans and IBM Plex Mono font families
- Added Carbon spacing scale (01-10)
- Replaced custom animations with Carbon fade-in animation

### 4. App Theme Wrapper ✅
**File:** `booking_system_frontend/src/App.tsx`
- Wrapped app in Carbon `<Theme theme="g100">` component
- G100 is Carbon's dark theme (gray 100)

### 5. TypeScript Fixes ✅
- Fixed unused import in BookingCard.tsx

## Current Status
- Build is running to test Carbon integration
- Core Carbon styles and tokens are in place
- Ready for component refactoring phase

## Next Steps (Pending)

### Phase 1: Component Refactoring
Need to update all custom components to use Carbon components:

1. **Common Components**
   - Replace custom Button with Carbon `<Button>`
   - Replace custom Input with Carbon `<TextInput>`
   - Replace custom Modal with Carbon `<Modal>`
   - Replace custom Card with Carbon `<Tile>` or `<StructuredListWrapper>`
   - Update LoadingSpinner to use Carbon `<Loading>`

2. **Layout Components**
   - Update Header to use Carbon `<Header>` and `<HeaderName>`
   - Update navigation with Carbon `<HeaderNavigation>`
   - Update Footer with Carbon styling

3. **Feature Components**
   - FlightCard: Use Carbon `<Tile>` with proper spacing
   - BookingCard: Use Carbon `<StructuredListWrapper>`
   - BookingModal: Use Carbon `<Modal>` and form components
   - UserIdentification: Use Carbon form components

### Phase 2: Icon Migration
- Replace Lucide icons with Carbon icons from `@carbon/icons-react`
- Common replacements:
  - `Plane` → `Airplane`
  - `Calendar` → `Calendar`
  - `Clock` → `Time`
  - `DollarSign` → `Currency`
  - `Baby` → `User` (or custom)

### Phase 3: Testing & Refinement
- Test all user flows with Carbon theme
- Verify responsive design
- Check accessibility compliance
- Fine-tune spacing and typography
- Test dark/light theme switching if needed

## Technical Considerations

### Carbon Theme Tokens
Carbon uses CSS custom properties for theming:
- `--cds-background` - Main background
- `--cds-layer-01/02/03` - Layered surfaces
- `--cds-text-primary/secondary` - Text colors
- `--cds-button-primary` - Primary action color
- `--cds-focus` - Focus indicator color
- `--cds-border-subtle/strong` - Border colors

### Carbon Component Props
Carbon components use specific prop patterns:
- Size: `sm`, `md`, `lg`, `xl`
- Kind: `primary`, `secondary`, `tertiary`, `ghost`, `danger`
- Disabled state handled via `disabled` prop
- Loading state via `loading` prop

### Breaking Changes
This theme change will:
- Remove space/cosmic visual metaphors
- Replace gradient backgrounds with solid Carbon colors
- Change from rounded corners to Carbon's sharp corners
- Update color palette from purple/pink to Carbon blue
- Replace custom animations with Carbon motion

## Challenges & Solutions

### Challenge 1: Space Theme Identity
**Issue:** Galaxium Travels has strong space branding  
**Solution:** Keep space-themed content/copy while using Carbon UI components

### Challenge 2: Component Compatibility
**Issue:** Custom components have different APIs than Carbon  
**Solution:** Create wrapper components if needed to maintain existing interfaces

### Challenge 3: Animation Loss
**Issue:** Custom float/twinkle animations won't fit Carbon  
**Solution:** Use Carbon's motion tokens for subtle transitions

## Files Modified So Far
1. `booking_system_frontend/src/index.css` - Carbon styles imported
2. `booking_system_frontend/tailwind.config.js` - Carbon colors added
3. `booking_system_frontend/src/App.tsx` - Theme wrapper added
4. `booking_system_frontend/src/components/bookings/BookingCard.tsx` - Import fix
5. `booking_system_frontend/package.json` - Carbon packages added

## Estimated Remaining Work
- **Component Refactoring:** 4-6 hours (20+ components)
- **Icon Migration:** 1-2 hours
- **Testing & Refinement:** 2-3 hours
- **Total:** 7-11 hours of development time

## Recommendation
The Carbon Design implementation is a substantial undertaking that will significantly change the application's visual identity. Consider:
1. Creating a feature branch for this work
2. Getting stakeholder approval on the design direction
3. Planning a phased rollout
4. Maintaining the space theme in a separate branch if needed

---
*Made with Bob*