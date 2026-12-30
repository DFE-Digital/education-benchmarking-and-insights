using Microsoft.AspNetCore.Mvc;
using Microsoft.AspNetCore.Mvc.Filters;
using Microsoft.AspNetCore.WebUtilities;

namespace Web.App.Attributes;

public class PersistRedirectUriQueryAttribute : ActionFilterAttribute
{
    public const string RedirectUriQuery = "redirectUri";

    public override void OnActionExecuting(ActionExecutingContext context)
    {
        context.HttpContext.Items[RedirectUriQuery] = context.HttpContext.Request.Query[RedirectUriQuery].ToString();
        base.OnActionExecuting(context);
    }

    public override void OnResultExecuting(ResultExecutingContext context)
    {
        var redirectUriValue = context.HttpContext.Items[RedirectUriQuery] as string;
        if (!string.IsNullOrWhiteSpace(redirectUriValue))
        {
            switch (context.Result)
            {
                case ViewResult view:
                    view.ViewData[RedirectUriQuery] = redirectUriValue;
                    break;
                case RedirectResult redirect:
                    redirect.Url = QueryHelpers.AddQueryString(redirect.Url, RedirectUriQuery, redirectUriValue);
                    break;
                case RedirectToActionResult redirect:
                    redirect.RouteValues ??= new RouteValueDictionary();
                    redirect.RouteValues[RedirectUriQuery] = redirectUriValue;
                    break;
                case RedirectToRouteResult redirect:
                    redirect.RouteValues ??= new RouteValueDictionary();
                    redirect.RouteValues[RedirectUriQuery] = redirectUriValue;
                    break;
            }
        }

        base.OnResultExecuting(context);
    }
}
