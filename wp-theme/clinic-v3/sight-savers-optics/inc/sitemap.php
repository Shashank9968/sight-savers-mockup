<?php
defined( 'ABSPATH' ) || exit;
/**
 * WordPress's own sitemap (/wp-sitemap.xml, also at /sitemap.xml) lists every published page. Keep it to the
 * site's real pages: pages that use one of this theme's templates, minus those marked noindex (search, privacy).
 * Old-site pages, folder placeholders (/tools/, /news/) and anything not built from the theme are left out.
 */
add_filter(
	'wp_sitemaps_posts_query_args',
	function ( $args, $post_type ) {
		if ( 'page' !== $post_type ) {
			return $args;
		}
		$noindex = array();
		foreach ( sso_pages() as $id => $p ) {
			if ( ! empty( $p['robots'] ) && false !== stripos( $p['robots'], 'noindex' ) ) {
				list( $lang, $key ) = explode( '/', $id, 2 );
				$noindex[]          = 'templates/' . $lang . '-' . str_replace( '/', '-', $key ) . '.php';
			}
		}
		$meta = array(
			array(
				'key'     => '_wp_page_template',
				'value'   => 'templates/',
				'compare' => 'LIKE',
			),
		);
		if ( $noindex ) {
			$meta[] = array(
				'key'     => '_wp_page_template',
				'value'   => $noindex,
				'compare' => 'NOT IN',
			);
		}
		$args['meta_query'] = $meta; // phpcs:ignore WordPress.DB.SlowDBQuery -- sitemap only, a few dozen pages
		return $args;
	},
	10,
	2
);
