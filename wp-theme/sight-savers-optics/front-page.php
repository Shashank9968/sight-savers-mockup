<?php
defined( 'ABSPATH' ) || exit;
/**
 * Front page. Always the Sight Savers home page: the front page's own Sight Savers template when it
 * has one, otherwise the English home page (so an old "Home" page's content never replaces the design).
 */
$sso_tpl = sso_mapped_template();
if ( '' === $sso_tpl || ! locate_template( $sso_tpl ) ) {
	$sso_tpl = 'templates/en-index.php';
}
require locate_template( $sso_tpl );
