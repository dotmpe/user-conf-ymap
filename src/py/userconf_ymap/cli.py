"""Command-line entry point.

See doc/TOOL_USERCONF_YMAP_CLI.md for the manual.
"""
from __future__ import annotations

import argparse
import logging
import os
import sys
from collections.abc import Mapping

from .leaf import ConfigError, ContextError
from .merge import run_merge_settings
from .profile import (
    Pipeline,
    make_pipeline,
    parse_env_profile,
    read_document_profile,
    resolve_profile,
)

__version__ = '0.0.2-dev'
__description__ = "Processor for templated config in Python/JSON"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="user-conf-ymap",
                                     description=__description__,
                                     epilog=__doc__)
    parser.add_argument('-V', '--version', action='version', version='%(prog)s '+__version__)
    # TODO: Can --quiet be made to overrule earlier debug/verbose arguments...
    #parser.add_argument("-q", "--quiet", action='store_true',
    #                    help='set output threshold warning and above')
    parser.add_argument("-v", "--verbose", action='store_true',
                        help='set output threshold info and above')
    parser.add_argument("-vv", "--debug", action='store_true',
                        help='set output threshold to lowest level')

    sub = parser.add_subparsers(dest="command", required=True,
                                prog='~')#, title='Sub commands')
    merge = sub.add_parser("merge", description="""Config object resolver and renderer.

The exact pipeline is configured from arguments, env, and the profile's
defaults. See manual for other current profiles and their default settings.

The output is one line (JSON object or string) per selector, or for all the
keys found at the maps selector.
""")
    merge.add_argument("yml")
    merge.add_argument("select", nargs="*")
    merge.add_argument("--profile", default=None,
                       help="name for pipeline configuration")
    merge.add_argument("-D", "--defines", default=None,
                       metavar='<scheme>:<filter>',
                       help="Selector (filter or function) to resolve definitions, default is a jq filter for yq (:first(.definitions[]|select(type==\"object\")))")
    merge.add_argument("-M", "--maps", default=None,
                       metavar='<scheme>:<filter>',
                       help="Selector (filter or function) to resolve template map, default is a jq filter for yq (:.maps)")
    merge.add_argument("-F", "--from", default=None, dest="source_format",
                       help="Source format hint")
    merge.add_argument("--default-resolver", default=None,
                       help="Default object resolver (yq or yrgb-hex)")
    merge.add_argument("--expander", default=None,
                       help="Expander for merge processor (default: placeholder)")
    #merge.add_argument("--store", default=None,
    #                   help="TODO: unused (default: none, other: json, rgb-palette)")
    #merge.add_argument("--store-from", default=None,
    #                   help="TODO: unused")
    merge.add_argument("-S", "--string", action='store_true', dest='single_string',
                       help="Change from template map to expand one single template per selector")
    return parser.parse_args(argv)


def pipeline_for_merge(
    args: argparse.Namespace,
    environ: Mapping[str, str] | None = None,
) -> Pipeline:
    """Build the merge pipeline from CLI fields, the env, and the document."""

    env_map = os.environ if environ is None else environ
    env = env_map.get("UC_YMAP_PROFILE")
    env_name, _, _ = parse_env_profile(env)
    document_name = None
    if args.profile is None and env_name is None:
        document_name = read_document_profile(args.yml, args.source_format)
    profile = resolve_profile(
        name=args.profile,
        defines=args.defines,
        maps=args.maps,
        default_resolver=args.default_resolver,
        expander=args.expander,
        #store=args.store,
        #store_from=args.store_from,
        document_name=document_name,
        env=env,
    )
    return make_pipeline(profile)


def main(argv: list[str] | None = None) -> None:
    args = parse_args(argv)

    if args.debug:
        level = logging.DEBUG
    elif args.verbose:
        level = logging.INFO
    else:
        level = logging.WARNING
    logging.basicConfig(
        level=level,
        format="%(asctime)s %(name)s %(levelname)s %(message)s",
    )

    if args.command == "merge":
        if not os.path.isfile(args.yml):
            print(f"user-conf-ymap: no such file {args.yml!r}", file=sys.stderr)
            sys.exit(1)
        try:
            pipeline = pipeline_for_merge(args)
            run_merge_settings(pipeline, args.yml, args.select, args.single_string)
        except (ConfigError, ContextError) as exc:
            print(f"user-conf-ymap: {exc}", file=sys.stderr)
            sys.exit(1)

if __name__ == "__main__":
    main()

# vim:fenc=utf-8
