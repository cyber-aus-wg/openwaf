// Moves focus to the new card's heading after a step change (feature 006). No inline script is allowed.
export function focusHeading(root) {
    const heading = root.querySelector('h1');
    if (heading) {
        heading.tabIndex = -1;
        heading.focus();
    }
}
