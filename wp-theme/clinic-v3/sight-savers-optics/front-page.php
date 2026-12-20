<?php
defined( 'ABSPATH' ) || exit;
/**
 * Front page. Always a Sight Savers page: the front page's own template when it has one,
 * otherwise the English home page (also when the front page is an old page on the default template).
 */
$sso_tpl = sso_mapped_template();
if ( '' === $sso_tpl || ! locate_template( $sso_tpl ) ) {
	$sso_tpl = 'templates/en-index.php';
}
require locate_template( $sso_tpl );
