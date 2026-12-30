# Localized poster content

The poster is a standalone product introduction for social sharing. Start with the localized ASO message and the verified use case that motivated the opening screenshots. Adapt the message for someone encountering a single image in a feed. Make the headline and real UI carry the core promise at phone feed size. Use the same audience vocabulary as the store listing where it reads naturally.

Default content hierarchy for each language:

1. App icon and localized product name.
2. One prominent **outcome-led headline**: what the app helps a person do, in one or two short lines. Avoid generic praise such as “revolutionary” or a list of technologies.
3. One supporting line explaining the core action or workflow.
4. A large, real capture from the supported device in the relevant language, inside an appropriate device frame. If several devices are supported, the primary workflow determines which device dominates.
5. One to three short supporting benefits. Add each only when it gives a distinct reason to try the app and fits at a readable size. Ground them in screens the user can reach.
6. A download CTA, QR code, App Store badge, or URL **only when the destination has been verified live**. Otherwise omit this block; do not invent availability.

Develop each requested headline in its locale. Keep the visual identity consistent, and adjust examples, line breaks, and spacing for each language. Check each export in a phone-sized preview and use the named placement’s crop or safe areas when supplied. Write the final poster text into the corresponding `copy/<locale>.md` and `manifest.json` `poster_copy` fields, with claim evidence in `evidence.md`.

If a trustworthy device capture is temporarily unavailable, prepare the poster copy and editable composition, mark the final poster pending, and identify the screen needed. Never fill the device frame with imagined app UI.
