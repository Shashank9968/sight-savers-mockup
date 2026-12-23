<?php
defined( 'ABSPATH' ) || exit;
/**
 * Addresses of the old website (before the 2026 redesign) that Google or other sites may still link to.
 * Once the old page is deleted, its address is a "not found" page; send the visitor, permanently (301),
 * to the matching new page instead. Pages that still exist are never redirected.
 */

/** Old page address => array( new page key, '#section' ). Key 'index' is the home page. */
function sso_old_pages() {
	return array(
		'rta-eye-test'              => array( 'eye-tests', '#rta' ),
		'low-vision-aids'           => array( 'low-vision', '' ),
		'ocutech-2'                 => array( 'low-vision', '#ocutech' ),
		'eyepal'                    => array( 'keratoconus', '' ),
		'eaglet'                    => array( 'keratoconus', '#tech' ),
		'speciality-contact-lenses' => array( 'specialty', '' ),
		'safety-glasses'            => array( 'eyewear', '' ),
		'contact-us'                => array( 'stores', '' ),
		'about-us'                  => array( 'about', '' ),
		'about-us-2'                => array( 'about', '' ),
		'about-us-3'                => array( 'about', '' ),
		'about-us-4'                => array( 'about', '' ),
		'about-me-2'                => array( 'about', '' ),
		'about-factory'             => array( 'about', '' ),
		'privacy-policy'            => array( 'privacy', '' ),
		'shop'                      => array( 'eyewear', '' ),
		'products'                  => array( 'eyewear', '' ),
		'wishlist'                  => array( 'eyewear', '' ),
		'compare'                   => array( 'eyewear', '' ),
		'product'                   => array( 'eyewear', '' ),
		'product-category'          => array( 'eyewear', '' ),
		'product-tag'               => array( 'eyewear', '' ),
		'product-brand'             => array( 'eyewear', '' ),
		'brand'                     => array( 'eyewear', '' ),
		'blog'                      => array( 'news/outstanding-optician-2026', '' ),
		'cart'                      => array( 'index', '' ),
		'checkout'                  => array( 'index', '' ),
		'my-account'                => array( 'index', '' ),
		'terms-conditions'          => array( 'index', '' ),
		'return-refund-policy'      => array( 'index', '' ),
		'delivery-policy'           => array( 'index', '' ),
		'sample-page'               => array( 'index', '' ),
		'home-mega-electronics'     => array( 'index', '' ),
	);
}

/** Old shop sections: first part of the address => new page key (e.g. /product/ray-ban-rb2140/ -> Frames). */
function sso_old_sections() {
	return array(
		'product'          => 'eyewear',
		'product-category' => 'eyewear',
		'product-tag'      => 'eyewear',
		'product-brand'    => 'eyewear',
		'brand'            => 'eyewear',
		'shop'             => 'eyewear',
		'category'         => 'index',
		'tag'              => 'index',
	);
}

/** Where an old address should go now: array( key, '#section' ), or null when it is not an old address. */
function sso_old_target( $rel ) {
	$rel   = strtolower( trim( (string) $rel, '/' ) );
	$pages = sso_old_pages();
	if ( isset( $pages[ $rel ] ) ) {
		return $pages[ $rel ];
	}
	$first    = strtok( $rel, '/' );
	$sections = sso_old_sections();
	if ( false !== $first && $first !== $rel && isset( $sections[ $first ] ) ) {
		return array( $sections[ $first ], '' );
	}
	return null;
}

add_action(
	'template_redirect',
	function () {
		if ( ! is_404() ) {
			return;
		}
		$path = wp_parse_url( isset( $_SERVER['REQUEST_URI'] ) ? wp_unslash( $_SERVER['REQUEST_URI'] ) : '', PHP_URL_PATH ); // phpcs:ignore WordPress.Security.ValidatedSanitizedInput
		$home = (string) wp_parse_url( home_url( '/' ), PHP_URL_PATH );
		$rel  = substr( (string) $path, strlen( rtrim( $home, '/' ) ) );
		$to   = sso_old_target( $rel );
		if ( null === $to ) {
			return;
		}
		wp_safe_redirect( sso_url( $to[0], 'en', $to[1] ), 301 );
		exit;
	},
	8 // before the static-site forwards (9) and WordPress's own redirects (10)
);

/*
 * WordPress normally answers a missing address by guessing a page with a similar name. With English and Arabic pages
 * of the same name, that guess can send English visitors to the Arabic page (/stores/ -> /ar/stores/). Show the
 * not-found page instead; the old-site addresses above are handled before this.
 */
add_filter( 'do_redirect_guess_404_permalink', '__return_false' );
