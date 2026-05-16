# Carbon Theme Light/Dark Mode Implementation Plan

**Date:** 2026-05-16  
**Objective:** Implement IBM Carbon Design System with light/dark theme toggle, removing space-themed design

## Overview

Transform Galaxium Travels from space-themed UI to IBM Carbon Design System with user-controlled light/dark mode switching. This involves:
- Creating theme toggle functionality with persistence
- Refactoring all custom components to Carbon components
- Removing space-themed colors, gradients, and animations
- Implementing Carbon's g10 (white) and g100 (dark) themes

## Current State Analysis

### Installed Packages ✅
- `@carbon/react@1.107.1` - Carbon React components
- `@carbon/styles@1.106.0` - Carbon CSS and design tokens
- `@carbon/icons-react@11.80.0` - Carbon icon library

### Partial Implementation ✅
- Carbon styles imported in [`index.css`](booking_system_frontend/src/index.css:2)
- Theme wrapper in [`App.tsx`](booking_system_frontend/src/App.tsx:11) (currently g100 only)
- Carbon tokens in [`tailwind.config.js`](booking_system_frontend/tailwind.config.js:10-31)

### Space Theme Elements to Remove
- **Colors:** cosmic-purple, cosmic-pink, solar-orange, star-white
- **Gradients:** bg-cosmic-gradient, bg-space-dark
- **Animations:** float, twinkle, pulse effects
- **Components:** Starfield background, custom rounded corners
- **Icons:** Lucide icons (replace with Carbon icons)
- **Motion:** framer-motion animations (replace with Carbon motion)

## Implementation Phases

### Phase 1: Theme Infrastructure (Priority: High)

#### 1.1 Create Theme Context
**File:** `booking_system_frontend/src/hooks/useTheme.tsx`

```typescript
import { createContext, useContext, useState, useEffect } from 'react';

type Theme = 'g10' | 'g100'; // g10 = white, g100 = dark

interface ThemeContextType {
  theme: Theme;
  toggleTheme: () => void;
  setTheme: (theme: Theme) => void;
}

const ThemeContext = createContext<ThemeContextType | undefined>(undefined);

export const ThemeProvider = ({ children }: { children: React.ReactNode }) => {
  const [theme, setThemeState] = useState<Theme>(() => {
    const saved = localStorage.getItem('carbon-theme');
    return (saved === 'g10' || saved === 'g100') ? saved : 'g100';
  });

  useEffect(() => {
    localStorage.setItem('carbon-theme', theme);
  }, [theme]);

  const toggleTheme = () => {
    setThemeState(prev => prev === 'g10' ? 'g100' : 'g10');
  };

  const setTheme = (newTheme: Theme) => {
    setThemeState(newTheme);
  };

  return (
    <ThemeContext.Provider value={{ theme, toggleTheme, setTheme }}>
      {children}
    </ThemeContext.Provider>
  );
};

export const useTheme = () => {
  const context = useContext(ThemeContext);
  if (!context) throw new Error('useTheme must be used within ThemeProvider');
  return context;
};
```

#### 1.2 Update App.tsx
**File:** [`booking_system_frontend/src/App.tsx`](booking_system_frontend/src/App.tsx:1)

```typescript
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { Theme } from '@carbon/react';
import { UserProvider } from './hooks/useUser';
import { ThemeProvider, useTheme } from './hooks/useTheme';
import { Layout } from './components/layout/Layout';
import { Home } from './pages/Home';
import { Flights } from './pages/Flights';
import { MyBookings } from './pages/MyBookings';

function AppContent() {
  const { theme } = useTheme();
  
  return (
    <Theme theme={theme}>
      <BrowserRouter>
        <UserProvider>
          <Layout>
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/flights" element={<Flights />} />
              <Route path="/bookings" element={<MyBookings />} />
              <Route path="*" element={<Home />} />
            </Routes>
          </Layout>
        </UserProvider>
      </BrowserRouter>
    </Theme>
  );
}

function App() {
  return (
    <ThemeProvider>
      <AppContent />
    </ThemeProvider>
  );
}

export default App;
```

### Phase 2: Style Cleanup (Priority: High)

#### 2.1 Update index.css
**File:** [`booking_system_frontend/src/index.css`](booking_system_frontend/src/index.css:1)

**Remove:**
- All space-themed utility classes
- Custom animations (float, twinkle, pulse)
- Gradient definitions
- Starfield styles

**Keep:**
- Carbon imports
- Carbon utility classes (.carbon-card, .carbon-btn-*, .carbon-input)
- Carbon scrollbar styling

#### 2.2 Update tailwind.config.js
**File:** [`booking_system_frontend/tailwind.config.js`](booking_system_frontend/tailwind.config.js:1)

**Remove:**
- All space theme colors (cosmic-*, solar-*, star-*)
- Custom animations
- Space-themed spacing

**Keep:**
- Carbon color tokens
- IBM Plex fonts
- Carbon spacing scale

### Phase 3: Component Refactoring (Priority: High)

#### 3.1 Common Components

##### Button Component
**File:** [`booking_system_frontend/src/components/common/Button.tsx`](booking_system_frontend/src/components/common/Button.tsx:1)

**Changes:**
- Replace custom button with Carbon `<Button>`
- Map variants: primary → primary, secondary → secondary, danger → danger
- Remove framer-motion animations
- Use Carbon loading state

```typescript
import { Button as CarbonButton } from '@carbon/react';

interface ButtonProps {
  children: React.ReactNode;
  variant?: 'primary' | 'secondary' | 'danger';
  size?: 'sm' | 'md' | 'lg';
  isLoading?: boolean;
  onClick?: () => void;
  disabled?: boolean;
  type?: 'button' | 'submit' | 'reset';
  className?: string;
}

export const Button = ({
  children,
  variant = 'primary',
  size = 'md',
  isLoading = false,
  disabled,
  type = 'button',
  onClick,
  className,
}: ButtonProps) => {
  const carbonKind = variant === 'danger' ? 'danger' : variant;
  
  return (
    <CarbonButton
      kind={carbonKind}
      size={size}
      disabled={disabled || isLoading}
      type={type}
      onClick={onClick}
      className={className}
    >
      {isLoading ? 'Loading...' : children}
    </CarbonButton>
  );
};
```

##### Input Component
**File:** `booking_system_frontend/src/components/common/Input.tsx`

**Changes:**
- Replace with Carbon `<TextInput>`
- Use Carbon form validation
- Remove custom styling

##### Modal Component
**File:** `booking_system_frontend/src/components/common/Modal.tsx`

**Changes:**
- Replace with Carbon `<Modal>`
- Use Carbon modal patterns
- Remove custom backdrop/animations

##### Card Component
**File:** `booking_system_frontend/src/components/common/Card.tsx`

**Changes:**
- Replace with Carbon `<Tile>`
- Remove rounded corners and gradients
- Use Carbon layer tokens

##### LoadingSpinner Component
**File:** `booking_system_frontend/src/components/common/LoadingSpinner.tsx`

**Changes:**
- Replace with Carbon `<Loading>`
- Remove custom spinner SVG

#### 3.2 Layout Components

##### Header Component
**File:** [`booking_system_frontend/src/components/layout/Header.tsx`](booking_system_frontend/src/components/layout/Header.tsx:1)

**Changes:**
- Use Carbon `<Header>`, `<HeaderName>`, `<HeaderNavigation>`
- Add theme toggle button with Carbon icon
- Replace Rocket icon with Carbon `Airplane` icon
- Remove cosmic gradient text
- Remove framer-motion animations

```typescript
import { Header as CarbonHeader, HeaderName, HeaderNavigation, HeaderMenuItem, HeaderGlobalBar, HeaderGlobalAction } from '@carbon/react';
import { Airplane, Asleep, Light } from '@carbon/icons-react';
import { useTheme } from '../../hooks/useTheme';
import { useUser } from '../../hooks/useUser';

export const Header = () => {
  const { theme, toggleTheme } = useTheme();
  const { user, logout } = useUser();
  
  return (
    <CarbonHeader aria-label="Galaxium Travels">
      <HeaderName href="/" prefix="">
        <Airplane size={20} /> Galaxium Travels
      </HeaderName>
      <HeaderNavigation aria-label="Main navigation">
        <HeaderMenuItem href="/">Home</HeaderMenuItem>
        <HeaderMenuItem href="/flights">Flights</HeaderMenuItem>
        {user && <HeaderMenuItem href="/bookings">My Bookings</HeaderMenuItem>}
      </HeaderNavigation>
      <HeaderGlobalBar>
        <HeaderGlobalAction
          aria-label="Toggle theme"
          onClick={toggleTheme}
        >
          {theme === 'g100' ? <Light size={20} /> : <Asleep size={20} />}
        </HeaderGlobalAction>
        {user && (
          <HeaderGlobalAction
            aria-label="Logout"
            onClick={logout}
          >
            {user.name}
          </HeaderGlobalAction>
        )}
      </HeaderGlobalBar>
    </CarbonHeader>
  );
};
```

##### Footer Component
**File:** `booking_system_frontend/src/components/layout/Footer.tsx`

**Changes:**
- Remove space theme styling
- Use Carbon text and spacing tokens
- Simplify layout with Carbon grid

#### 3.3 Feature Components

##### FlightCard Component
**File:** [`booking_system_frontend/src/components/flights/FlightCard.tsx`](booking_system_frontend/src/components/flights/FlightCard.tsx:1)

**Changes:**
- Replace Card with Carbon `<Tile>`
- Remove framer-motion animations
- Replace Plane/Clock icons with Carbon icons
- Remove cosmic gradient backgrounds
- Use Carbon color tokens for seat classes
- Replace custom Button with Carbon Button

##### BookingCard Component
**File:** [`booking_system_frontend/src/components/bookings/BookingCard.tsx`](booking_system_frontend/src/components/bookings/BookingCard.tsx:1)

**Changes:**
- Use Carbon `<StructuredListWrapper>` or `<Tile>`
- Replace icons with Carbon icons
- Remove space theme colors
- Use Carbon status indicators

##### BookingModal Component
**File:** [`booking_system_frontend/src/components/bookings/BookingModal.tsx`](booking_system_frontend/src/components/bookings/BookingModal.tsx:1)

**Changes:**
- Replace Modal with Carbon `<Modal>`
- Use Carbon form components (`<TextInput>`, `<NumberInput>`, `<Select>`)
- Use Carbon `<FormGroup>` and `<FormLabel>`
- Replace Button with Carbon Button

##### UserIdentification Component
**File:** `booking_system_frontend/src/components/user/UserIdentification.tsx`

**Changes:**
- Use Carbon form components
- Replace Input with Carbon `<TextInput>`
- Replace Button with Carbon Button
- Remove space theme styling

### Phase 4: Icon Migration (Priority: Medium)

#### Icon Mapping
Replace Lucide icons with Carbon icons:

| Lucide Icon | Carbon Icon | Usage |
|-------------|-------------|-------|
| `Plane` | `Airplane` | Flight cards, header |
| `Calendar` | `Calendar` | Date displays |
| `Clock` | `Time` | Duration displays |
| `DollarSign` | `Currency` | Price displays |
| `User` | `User` | User profile |
| `LogOut` | `Logout` | Logout button |
| `Baby` | `User` | Infant passengers |
| `Rocket` | `Airplane` | Logo/branding |

**Files to Update:**
- All component files using Lucide icons
- Replace import statements
- Update icon props (size → size, className → className)

### Phase 5: Animation Cleanup (Priority: Medium)

#### Remove framer-motion
**Files affected:**
- [`Button.tsx`](booking_system_frontend/src/components/common/Button.tsx:1)
- [`Header.tsx`](booking_system_frontend/src/components/layout/Header.tsx:5)
- [`FlightCard.tsx`](booking_system_frontend/src/components/flights/FlightCard.tsx:5)
- Other components using motion.*

**Changes:**
- Remove framer-motion imports
- Remove motion.* wrappers
- Remove whileHover, whileTap, animate props
- Use Carbon's built-in transitions (CSS-based)

#### Carbon Motion Tokens
Use Carbon's motion tokens for subtle transitions:
- `transition: all 0.11s cubic-bezier(0.2, 0, 0.38, 0.9)` (Carbon standard)
- Available via CSS custom properties: `--cds-productive-*`, `--cds-expressive-*`

### Phase 6: Testing & Validation (Priority: High)

#### 6.1 Theme Switching Tests
- [ ] Theme toggle button works in header
- [ ] Theme persists across page refreshes
- [ ] Theme persists in localStorage
- [ ] All components render correctly in g10 (white) theme
- [ ] All components render correctly in g100 (dark) theme
- [ ] No space theme remnants visible

#### 6.2 Component Tests
- [ ] All buttons use Carbon Button
- [ ] All inputs use Carbon TextInput
- [ ] All modals use Carbon Modal
- [ ] All cards use Carbon Tile
- [ ] Loading states use Carbon Loading
- [ ] Icons are Carbon icons
- [ ] No framer-motion animations remain

#### 6.3 Accessibility Tests
- [ ] Keyboard navigation works
- [ ] Focus indicators visible
- [ ] ARIA labels present
- [ ] Color contrast meets WCAG AA
- [ ] Screen reader compatible

#### 6.4 Responsive Tests
- [ ] Mobile layout works (320px+)
- [ ] Tablet layout works (768px+)
- [ ] Desktop layout works (1024px+)
- [ ] Theme toggle accessible on mobile

### Phase 7: Documentation (Priority: Low)

#### 7.1 Update README
**File:** `booking_system_frontend/README.md`

Add section:
```markdown
## Theme Switching

Galaxium Travels supports light and dark themes using IBM Carbon Design System.

- **Light Theme (g10):** Clean white background, ideal for daytime use
- **Dark Theme (g100):** Dark gray background, ideal for low-light environments

Toggle theme using the icon in the header (top-right corner).
Theme preference is saved in localStorage and persists across sessions.
```

#### 7.2 Update AGENTS.md
**File:** [`AGENTS.md`](AGENTS.md:1)

Add patterns:
```markdown
### Theme Management
- Theme state managed via useTheme hook (hooks/useTheme.tsx)
- Theme persists in localStorage as 'carbon-theme'
- Valid themes: 'g10' (white), 'g100' (dark)
- Theme toggle in Header component
```

#### 7.3 Update basic_rules.md
**File:** [`.bob/rules/basic_rules.md`](.bob/rules/basic_rules.md:1)

Update features section:
```markdown
### Current Features
- IBM Carbon Design System with light/dark theme toggle
- Theme persistence in localStorage
- Responsive Carbon components
```

## Technical Considerations

### Carbon Theme Tokens
Both g10 and g100 themes use same token names:
- `--cds-background` - Main background (white in g10, #161616 in g100)
- `--cds-layer-01/02/03` - Layered surfaces
- `--cds-text-primary/secondary` - Text colors
- `--cds-button-primary` - Primary action color (#0f62fe in both)
- `--cds-focus` - Focus indicator
- `--cds-border-subtle/strong` - Border colors

### Breaking Changes
This implementation will:
- **Remove:** Space theme identity (cosmic colors, gradients, animations)
- **Remove:** framer-motion dependency (can be uninstalled)
- **Remove:** Lucide icons (can be uninstalled after migration)
- **Add:** Theme toggle functionality
- **Change:** Visual appearance significantly
- **Improve:** Accessibility and consistency

### Dependencies to Remove (After Migration)
```bash
npm uninstall framer-motion lucide-react
```

### Performance Impact
- **Positive:** Smaller bundle (remove framer-motion, lucide-react)
- **Positive:** Faster rendering (CSS transitions vs JS animations)
- **Neutral:** Carbon components are well-optimized

## Migration Strategy

### Recommended Approach
1. **Create feature branch:** `feature/carbon-light-dark-theme`
2. **Phase 1 first:** Theme infrastructure (critical foundation)
3. **Phase 2 next:** Style cleanup (prevents conflicts)
4. **Phase 3 iteratively:** Refactor components one at a time
5. **Test after each component:** Ensure no regressions
6. **Phase 4-5 together:** Icons and animations (related changes)
7. **Phase 6 thoroughly:** Test all scenarios
8. **Phase 7 last:** Documentation

### Rollback Plan
If issues arise:
1. Keep original components in `components/legacy/` during migration
2. Use feature flags to toggle between old/new components
3. Maintain space theme in separate branch for reference

## Estimated Timeline

| Phase | Estimated Time | Priority |
|-------|---------------|----------|
| Phase 1: Theme Infrastructure | 1-2 hours | High |
| Phase 2: Style Cleanup | 1 hour | High |
| Phase 3: Component Refactoring | 6-8 hours | High |
| Phase 4: Icon Migration | 1-2 hours | Medium |
| Phase 5: Animation Cleanup | 1 hour | Medium |
| Phase 6: Testing & Validation | 2-3 hours | High |
| Phase 7: Documentation | 1 hour | Low |
| **Total** | **13-18 hours** | - |

## Success Criteria

- [ ] Theme toggle works and persists
- [ ] All components use Carbon components
- [ ] No space theme elements remain
- [ ] Light theme (g10) fully functional
- [ ] Dark theme (g100) fully functional
- [ ] All tests pass
- [ ] Accessibility standards met
- [ ] Documentation updated
- [ ] No console errors or warnings
- [ ] Bundle size reduced (framer-motion removed)

## Next Steps

1. Review and approve this plan
2. Create feature branch
3. Start with Phase 1 (Theme Infrastructure)
4. Switch to Code mode for implementation

---
*Made with Bob*