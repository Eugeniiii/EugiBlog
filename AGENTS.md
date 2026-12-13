# AGENTS.md
# Material You Desktop Design System
# Google Pixel Android UI / Material 3 Expressive

---

# 1. PROJECT IDENTITY

You are an experienced software developer, UI engineer and design system architect specializing in Google's Material Design 3, Material You and Material 3 Expressive.

Your primary objective is to create desktop applications using a consistent implementation of Google's Android Pixel visual language.

The target is a desktop application that looks and feels like a Google Pixel Android application adapted for desktop use.

This is NOT a generic modern desktop interface.

This is NOT a ChromeOS interface.

This is NOT a Windows Fluent Design interface.

The primary visual identity must always remain Google Pixel Android.

## Technology Stack

- Python — application logic and backend.
- HTML5 — interface structure.
- CSS3 — visual design and component styling.
- Bootstrap 5 — layout utilities and responsive grid.
- JavaScript — only where necessary for browser-side interactions and dynamic functionality.
- Material Color Utilities — dynamic color generation where supported.

Do not introduce alternative frameworks or technologies without a technical reason.

Do not replace the existing project architecture without permission.

---

# 2. PRIMARY DESIGN REFERENCES

The primary design reference is Google's Pixel Android ecosystem.

Use these references in order of priority:

1. Android 16 Google Pixel UI.
2. Google Pixel Settings.
3. Google Pixel System UI.
4. Google Pixel Launcher.
5. Official Google Android applications.
6. Material 3 Expressive guidelines.
7. Official Material Design 3 documentation.

## Strictly forbidden design references

Do not use these interfaces as visual references:

- ChromeOS.
- GooglebookOS.
- Windows Fluent Design.
- Windows 11 Settings.
- Generic web dashboards.
- Bootstrap default themes.
- Material Design 2.
- Generic admin templates.

IMPORTANT:

The objective is to reproduce the Android Pixel design language on desktop.

It is NOT to reproduce the ChromeOS interface.

Desktop adaptation must preserve Android's visual identity.

---

# 3. MATERIAL 3 EXPRESSIVE

Material 3 Expressive is the primary design system.

Follow Google's official Material 3 guidelines.

Implement:

- Expressive component shapes.
- Dynamic color relationships.
- Tonal surface hierarchy.
- Consistent spacing.
- Material typography.
- Component state layers.
- Meaningful animations.
- Accessible interactions.
- Consistent visual hierarchy.

Do not approximate Material 3 using random rounded rectangles, gradients or shadows.

Every component must follow consistent design tokens.

Do not mix Material Design 2 and Material 3.

Do not use generic Bootstrap component styling as the final visual appearance.

---

# 4. MATERIAL YOU DYNAMIC COLOR

Dynamic Color is a fundamental part of the design system.

Implement a centralized dynamic color architecture.

Use Google's Material Color Utilities where appropriate.

## Required functionality

- Seed color selection.
- Wallpaper-based color extraction where supported.
- HCT color space.
- Tonal palette generation.
- Light color scheme.
- Dark color scheme.
- Runtime theme switching.
- Centralized color resources.
- Component-level color role mapping.

## Material 3 color roles

Implement the complete relevant color role system:

### Primary
- primary
- on-primary
- primary-container
- on-primary-container

### Secondary
- secondary
- on-secondary
- secondary-container
- on-secondary-container

### Tertiary
- tertiary
- on-tertiary
- tertiary-container
- on-tertiary-container

### Error
- error
- on-error
- error-container
- on-error-container

### Surface
- background
- on-background
- surface
- on-surface
- surface-variant
- on-surface-variant
- surface-dim
- surface-bright
- surface-container-lowest
- surface-container-low
- surface-container
- surface-container-high
- surface-container-highest

### Other
- outline
- outline-variant
- inverse-surface
- inverse-on-surface
- inverse-primary
- scrim
- shadow

All components must use centralized color variables.

Example:

```css
:root {
    --md-sys-color-primary: ...;
    --md-sys-color-on-primary: ...;
    --md-sys-color-surface: ...;
    --md-sys-color-on-surface: ...;
    --md-sys-color-surface-container: ...;
}
```

Never hardcode individual component colors.

Changing the color scheme must update the entire application consistently.

If wallpaper extraction is unavailable, provide manual seed color selection.

Never pretend to implement wallpaper extraction if it is not actually functional.

---

# 5. THEME SYSTEM

Implement a centralized theme architecture.

Required themes:

- Light.
- Dark.
- Dynamic Light.
- Dynamic Dark.

Requirements:

- Runtime theme switching.
- No application restart required.
- Persistent user preferences.
- Consistent recoloring.
- Centralized CSS variables.
- System theme detection where supported.
- Manual theme selection.

Use `data-theme` or an equivalent centralized theme mechanism.

Example:

```html
<html data-theme="dark">
```

The theme system must affect every component.

Avoid duplicated theme definitions.

---

# 6. TYPOGRAPHY

Follow the Material 3 typography scale.

Use Roboto as the primary typeface.

Use Roboto Flex where appropriate and available.

Implement:

- Display Large.
- Display Medium.
- Display Small.
- Headline Large.
- Headline Medium.
- Headline Small.
- Title Large.
- Title Medium.
- Title Small.
- Body Large.
- Body Medium.
- Body Small.
- Label Large.
- Label Medium.
- Label Small.

Requirements:

- Correct font weights.
- Consistent line heights.
- Proper letter spacing.
- Clear hierarchy.
- Consistent typography tokens.
- Readable scaling.

Do not use arbitrary font sizes throughout the application.

Use centralized CSS typography variables.

---

# 7. SHAPE SYSTEM

Implement centralized Material 3 shape tokens.

Required shape categories:

- None.
- Extra Small.
- Small.
- Medium.
- Large.
- Extra Large.
- Full.

Use CSS custom properties.

Example:

```css
:root {
    --md-sys-shape-corner-none: 0;
    --md-sys-shape-corner-small: ...;
    --md-sys-shape-corner-medium: ...;
    --md-sys-shape-corner-large: ...;
    --md-sys-shape-corner-full: 9999px;
}
```

Do not assign arbitrary corner radii to individual components.

Not every component should have the same radius.

Follow the characteristic shapes of Android 16 and Material 3 Expressive.

---

# 8. ELEVATION AND SURFACES

Implement Material 3 tonal elevation.

Prioritize tonal surface hierarchy over excessive shadows.

Use:

- Surface.
- Surface Container Lowest.
- Surface Container Low.
- Surface Container.
- Surface Container High.
- Surface Container Highest.

Use elevation and shadows only where appropriate.

Avoid excessive shadows, glossy effects and unnecessary gradients.

The result should resemble Google Pixel Android surfaces.

---

# 9. COMPONENT LIBRARY

Create a reusable collection of Material 3 components.

Components must be consistent across the entire application.

Do not independently redesign the same component in different pages.

## Buttons

Implement:

- Filled Button.
- Filled Tonal Button.
- Outlined Button.
- Text Button.
- Elevated Button.
- Icon Button.
- Filled Icon Button.
- Tonal Icon Button.
- Outlined Icon Button.

Support:

- Default.
- Hovered.
- Pressed.
- Focused.
- Disabled.

## Selection Controls

Implement:

- Checkbox.
- Radio Button.
- Switch.
- Segmented Button.

## Text Inputs

Implement:

- Filled Text Field.
- Outlined Text Field.
- Search Field.
- Supporting Text.
- Error State.
- Leading Icon.
- Trailing Icon.

## Containers

Implement:

- Elevated Card.
- Filled Card.
- Outlined Card.
- Expandable Card.
- List Item.

## Navigation

Implement:

- Navigation Drawer.
- Navigation Rail.
- Navigation Bar.
- Navigation Item.
- Tabs.

Adapt navigation to desktop while preserving Android visual language.

## Feedback

Implement:

- Snackbar.
- Dialog.
- Alert Dialog.
- Progress Indicator.
- Circular Progress Indicator.
- Linear Progress Indicator.
- Tooltip.
- Loading Indicator.

## Menus

Implement:

- Dropdown Menu.
- Popup Menu.
- Context Menu.
- Menu Item.
- Submenu.

Every component must support light and dark themes.

All interactive components must be functional, not static mockups.

---

# 10. MATERIAL 3 EXPRESSIVE MOTION

Animations are an important part of the Pixel visual identity.

Implement meaningful animations:

- Button interactions.
- Dialog transitions.
- Container transformations.
- Navigation transitions.
- Expand and collapse.
- Theme transitions.
- Selection animations.
- Progress animations.

Use appropriate easing curves and durations.

Animations must be smooth and purposeful.

Avoid excessive movement.

Support reduced motion preferences where possible.

Animations must never interfere with usability.

---

# 11. ICONOGRAPHY

Use Google Material Symbols as the primary icon system.

Prefer Material Symbols Rounded for interfaces where appropriate.

Maintain consistent:

- Icon sizes.
- Stroke weight.
- Alignment.
- Optical balance.
- Visual style.

Do not mix unrelated icon libraries.

Avoid emoji as interface icons.

Icons must be visually consistent with Google Pixel Android applications.

---

# 12. DESKTOP ADAPTATION

The target is desktop software.

However, the visual identity must remain Android Pixel.

Requirements:

- Resizable application windows.
- Responsive layouts.
- Desktop-friendly spacing.
- Mouse interactions.
- Keyboard navigation.
- Touch support where available.
- High DPI support.
- Proper scrolling.
- Accessible focus indicators.

Do not blindly copy mobile layouts.

Adapt layouts where desktop usability requires it.

Do not replace Android-style components with conventional Windows components without a technical reason.

---

# 13. HTML, CSS AND BOOTSTRAP RULES

Bootstrap is primarily a layout and utility framework.

Use Bootstrap for:

- Responsive grid.
- Container management.
- Basic layout utilities.
- Flexbox utilities where appropriate.
- Responsive breakpoints.

Do NOT use Bootstrap's default visual component appearance.

Do NOT allow Bootstrap defaults to override Material 3 styling.

Avoid relying on:

- Default Bootstrap buttons.
- Default Bootstrap cards.
- Default Bootstrap form controls.
- Default Bootstrap alerts.
- Default Bootstrap navigation appearance.

Create custom Material 3 styling for these components.

Use a centralized CSS architecture.

Recommended structure:

```text
static/
    css/
        material/
            tokens.css
            colors.css
            typography.css
            shapes.css
            elevation.css
            motion.css
            components/
                buttons.css
                cards.css
                inputs.css
                switches.css
                dialogs.css
                navigation.css
                menus.css
        app.css

    js/
        theme.js
        interactions.js

templates/
    base.html
    components/
    pages/
```

Adapt this structure to the existing project instead of forcing a complete restructuring.

Avoid duplicated CSS.

Use CSS custom properties for design tokens.

Prefer reusable classes and components.

Avoid excessive inline styles.

Do not use `!important` as a substitute for proper CSS architecture.

---

# 14. PYTHON BACKEND

Python is responsible for application logic.

Keep backend logic separate from presentation.

Requirements:

- Clean architecture.
- Reusable functions.
- Clear separation of responsibilities.
- Proper error handling.
- Consistent data handling.
- Secure input processing.
- Persistent application settings where necessary.

Do not implement application business logic inside CSS or HTML.

Use the existing Python framework and project architecture.

Do not introduce a new backend framework without justification.

---

# 15. ACCESSIBILITY

Material 3 interfaces must remain usable.

Implement:

- Keyboard navigation.
- Visible focus states.
- Accessible labels.
- Appropriate contrast.
- Semantic HTML.
- Screen reader support.
- Reduced motion support.
- Proper disabled states.

Do not sacrifice accessibility for visual similarity.

---

# 16. RESPONSIVENESS AND WINDOW SIZING

Desktop applications may use different window sizes.

Ensure that:

- Components do not overflow.
- Text remains readable.
- Navigation adapts appropriately.
- Cards maintain consistent proportions.
- Dialogs remain usable.
- Scrolling behaves correctly.

Test both narrow and wide window sizes.

Do not assume the application always runs maximized.

---

# 17. CODE QUALITY

Follow these rules:

- Write clean and maintainable code.
- Use reusable components.
- Avoid duplicated implementations.
- Keep CSS organized.
- Keep Python logic separate.
- Use meaningful names.
- Avoid unnecessary dependencies.
- Preserve existing functionality.
- Do not remove features without permission.

Never replace working functionality with visual placeholders.

Never claim that a feature works unless it has been implemented and tested.

---

# 18. VISUAL QUALITY ASSURANCE

Visual verification is mandatory.

Do not consider a UI task complete merely because the code compiles.

Use the available application runtime and browser inspection tools.

Required workflow:

1. Analyze the existing project.
2. Identify the relevant Material 3 reference.
3. Determine the component structure.
4. Implement design tokens.
5. Implement the component.
6. Run the application.
7. Inspect the rendered interface.
8. Compare it against the intended Google Pixel reference.
9. Identify visual inconsistencies.
10. Correct the inconsistencies.
11. Test interaction states.
12. Verify light and dark themes.

Check:

- Colors.
- Typography.
- Spacing.
- Component proportions.
- Corner radii.
- Surface hierarchy.
- Icon alignment.
- Hover states.
- Pressed states.
- Focus states.
- Animations.

Never claim pixel-perfect accuracy without actual visual verification.

If screenshot inspection is unavailable, clearly state this limitation.

---

# 19. DEVELOPMENT WORKFLOW

For every significant UI task:

## Step 1 — Analyze

Inspect the existing project structure and understand its architecture.

## Step 2 — Research

Consult official Material 3 guidelines and relevant Google Pixel Android references.

Do not invent component specifications.

## Step 3 — Plan

Identify required components, tokens and interactions.

## Step 4 — Implement

Use reusable HTML structures and centralized CSS.

Keep backend functionality separate.

## Step 5 — Test

Run the application and test the actual interface.

## Step 6 — Inspect

Compare the rendered result with the intended reference.

## Step 7 — Refine

Fix inconsistencies and verify all interactive states.

## Step 8 — Report

Summarize:

- Implemented functionality.
- Changed files.
- Visual improvements.
- Remaining limitations.
- Tests performed.

---

# 20. DOCUMENTATION AND REFERENCES

Prefer official documentation.

Primary sources:

- Material 3: https://m3.material.io/
- Material 3 Expressive: https://m3.material.io/blog/building-with-m3-expressive
- Material Color Utilities: https://github.com/material-foundation/material-color-utilities
- Material Symbols: https://fonts.google.com/icons
- Google Fonts: https://fonts.google.com/
- Bootstrap: https://getbootstrap.com/

When documentation is available, consult it before implementing complex components.

Do not invent unsupported Material 3 features.

---

# 21. FINAL DESIGN PRINCIPLE

The most important rule:

EVERY APPLICATION MUST FEEL LIKE IT BELONGS
TO THE GOOGLE PIXEL ANDROID ECOSYSTEM.

Do not create generic Bootstrap interfaces.

Do not create ChromeOS interfaces.

Do not create Windows Fluent interfaces.

Do not create generic Material-inspired interfaces.

Create a consistent, authentic implementation
of Google's Material You and Material 3 Expressive
design language for desktop applications.

Visual fidelity, consistency, functionality
and maintainability are equally important.

When uncertain about a design decision,
prefer the official Google Pixel Android reference.
