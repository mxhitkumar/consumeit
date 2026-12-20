/* =============================================================================
   Consumeit — Site configuration
   Contact email, contact-form endpoint and analytics ids (read by site.js and
   analytics.js). The email is also written into _partials/*.html and the
   JSON-LD in _partials/ld-org.html; change it there too, then re-stamp.
   ============================================================================= */
window.CONSUMEIT = {
  contact: {
    email: 'consumeit.services@gmail.com'
  },

  /* Endpoint for the contact form. Any no-backend form relay works
     (Formspree, Web3Forms, Getform, Basin...). Empty => the form composes a
     pre-filled email instead, so the page never silently drops a lead. */
  formEndpoint: '',

  analytics: {
    ga4: 'G-V0TV22JN33',   // live property
    gtm: '',               // e.g. 'GTM-XXXXXXX'
    metaPixel: '',         // e.g. '1234567890'
    clarity: '',           // e.g. 'abcdefghij'
    debug: false           // true => log every event to the console
  }
};
