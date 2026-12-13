/* =========================================================================
   PUSHPRESS SETTINGS: the only file Chad or the studio needs to edit.
   Leave a value empty ("") and the site falls back to its built-in version.
   ========================================================================= */
window.SENGS_CONFIG = {
  // Core: the subdomain of Seng's PushPress account, e.g. "sengs" for sengs.pushpress.com
  // Found in Core > Schedule > Calendar > Public Calendar > Public / Embeddable Calendar.
  pushpressSubdomain: "",

  // Grow (if Seng's has it): the link to the Free Trial Class Calendar.
  // Grow > Calendars > Calendar Settings > Free Trial Class > share link.
  growTrialCalendarUrl: "",

  // Grow (if Seng's has it): the link to a short "Join the waitlist" form,
  // for parents whose child's age group is full.
  growWaitlistFormUrl: "",

  // Fallback while PushPress Grow isn't set up: where the free-class form is sent.
  // The current sengsmma.ca form posts to the studio's own endpoint; put its URL here.
  // Empty = the form opens an email to the gym instead.
  formEndpoint: "",

  // Where trial requests go if formEndpoint is empty.
  gymEmail: "SengMAF@gmail.com"
};
